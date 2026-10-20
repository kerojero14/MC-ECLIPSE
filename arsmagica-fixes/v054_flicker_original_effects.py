#!/usr/bin/env python3
"""v0.54 CP4: make all 13 Flicker modes meaningful; restore missing core effects.

The v0.39 "extra" operators were partial placeholders:
- Butchery hit adults for only 6 instead of the original kill.
- Felled Oak broke a single log rather than connected tree blocks.
- Fishing had only cod/salmon and lacked junk/treasure classes.
- Moonstone Attractor moved existing gem drops, not moonstone meteors.
This adjusts those four while preserving the 13-mode original parity inventory,
NBT, bounded chunk scanning and neutral-etherium energy gating.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v054_flicker_original_effects.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=base/"common/block/flicker/EclipseFlickerExtraOperators.java"
s=p.read_text(encoding="utf-8")
def replace_method(method,code):
    global s
    anchor="    private static boolean "+method+"("
    if s.count(anchor)!=1:raise RuntimeError("v0.54 missing Flicker method "+method)
    start=s.index(anchor);opening=s.index("{",start);depth=0;end=None
    for i in range(opening,len(s)):
        if s[i]=="{":depth+=1
        elif s[i]=="}":
            depth-=1
            if depth==0:end=i+1;break
    if end is None:raise RuntimeError("Unbalanced method "+method)
    s=s[:start]+code.strip("\n")+s[end:]
insert='import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;\n'
if s.count("import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;\n")!=1:
    raise RuntimeError("Unexpected imports")
s=s.replace("import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;\n",
            "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;\n"+insert,1)
if s.count("import java.util.List;\n")!=1:raise RuntimeError("Expected imports")
s=s.replace("import java.util.List;\n","import java.util.List;\nimport java.util.ArrayDeque;\nimport java.util.HashSet;\nimport java.util.Set;\n",1)
replace_method("butchery","""    private static boolean butchery(ServerLevel level, BlockPos origin) {
        // AM2 Butchery kills one non-baby farm animal per successful cycle.
        // Tamed pets are excluded; no energy = no damage.
        for (Animal animal : level.getEntitiesOfClass(Animal.class, new AABB(origin).inflate(5),
                a -> a.isAlive() && !a.isBaby()
                        && !(a instanceof net.minecraft.world.entity.TamableAnimal tame && tame.isTame()))) {
            if (!energy(level, origin, 15)) return false;
            animal.hurt(level.damageSources().magic(), 500f);
            return true;
        }
        return false;
    }""")
replace_method("felledOak","""    private static boolean felledOak(ServerLevel level, BlockPos origin) {
        // AM2 Felled Oak: fell a connected tree section, not a single log.
        // Bounded BFS, only loaded chunks, and 12 energy per harvested log.
        for (BlockPos candidate : BlockPos.betweenClosed(origin.offset(-4,-2,-4),
                origin.offset(4,4,4))) {
            BlockPos trunk = candidate.immutable();
            if (!level.hasChunkAt(trunk) || !level.getBlockState(trunk).is(BlockTags.LOGS)) continue;
            ArrayDeque<BlockPos> pending = new ArrayDeque<>();
            Set<BlockPos> seen = new HashSet<>();
            pending.add(trunk);
            int removed = 0;
            while (!pending.isEmpty() && seen.size()<96 && removed<6) {
                BlockPos at=pending.removeFirst();
                if (!seen.add(at) || at.distSqr(origin)>144d || !level.hasChunkAt(at)
                        || !level.getBlockState(at).is(BlockTags.LOGS)) continue;
                if (!energy(level,origin,12)) return removed>0;
                if (level.destroyBlock(at,true)) removed++;
                for (net.minecraft.core.Direction dir : net.minecraft.core.Direction.values())
                    if (!seen.contains(at.relative(dir))) pending.addLast(at.relative(dir));
            }
            return removed>0;
        }
        return false;
    }""")
replace_method("fishing","""    private static boolean fishing(ServerLevel level, BlockPos origin) {
        if (level.getGameTime()%200!=0) return false;
        boolean water=false;
        for (BlockPos candidate : BlockPos.betweenClosed(origin.offset(-2,-1,-2),
                origin.offset(2,0,2))) {
            if (level.hasChunkAt(candidate) && level.getFluidState(candidate).is(FluidTags.WATER)) {
                water=true;break;
            }
        }
        if (!water || !energy(level,origin,24)) return false;
        // Original AM2 includes fish, junk and treasure. Weighted buckets
        // are kept intentionally bounded and never produce multiple rewards.
        int roll=level.random.nextInt(100);
        ItemStack catchStack;
        if (roll<80) catchStack=new ItemStack(roll<10?Items.SALMON:Items.COD);
        else if (roll<95) {
            net.minecraft.world.item.Item[] junk={Items.LEATHER,Items.BONE,Items.STRING,
                    Items.BOWL,Items.STICK,Items.ROTTEN_FLESH};
            catchStack=new ItemStack(junk[level.random.nextInt(junk.length)]);
        } else {
            net.minecraft.world.item.Item[] treasure={Items.NAME_TAG,Items.SADDLE,
                    Items.ENCHANTED_BOOK,Items.BOW};
            catchStack=new ItemStack(treasure[level.random.nextInt(treasure.length)]);
        }
        Block.popResource(level,origin.above(),catchStack);
        return true;
    }""")
replace_method("moonstoneAttractor","""    private static boolean moonstoneAttractor(ServerLevel level, BlockPos origin) {
        // In AM2 the operator redirects meteor arrivals, NOT dropped gem items.
        // In 1.20.1 no native moonstone meteor is spawned by the base, so a
        // bounded single falling moonstone ore represents a power-gated arrival.
        if (level.getGameTime()%2400 != 0 || !level.canSeeSky(origin.above())) return false;
        BlockPos entry=origin.above(16);
        if (entry.getY()>=level.getMaxBuildHeight() || !level.hasChunkAt(entry)
                || !level.getBlockState(entry).isAir()) return false;
        if (!energy(level,origin,200)) return false;
        net.minecraft.world.entity.item.FallingBlockEntity.fall(level,entry,
                AMBlocks.MOONSTONE_ORE.get().defaultBlockState());
        return true;
    }""")
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
q=props.read_text(encoding="utf-8")
if q.count("mod_version=1.5.0-restored.53")!=1:raise RuntimeError("Expected v0.53 base")
props.write_text(q.replace("mod_version=1.5.0-restored.53","mod_version=1.5.0-restored.54"),encoding="utf-8")
print("PASS v0.54 CP4: all 13 operator modes; Butchery, tree felling, fishing loot, meteor attraction")
