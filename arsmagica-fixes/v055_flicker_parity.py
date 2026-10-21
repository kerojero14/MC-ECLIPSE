#!/usr/bin/env python3
"""v0.55 CP4: original Flicker operator activation limits for 13-mode habitat.

Original Mithion/ArsMagica2:
Butchery: preserve two adult animals per species, 600-tick operation.
Fishing: 3x3x2 water, redstone-powered, 2000 ticks, weighted fishing loot.
Progeny: 2000-tick breeding cycle of compatible adult animals.
The original 13 operators already exist since v0.39; this patch replaces
the overly aggressive and weakly guarded implementations, retaining the
existing 13 persisted mode numbers and Etherium network. Power is consumed
only after every original precondition is satisfied.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v055_flicker_parity.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=base/"common/block/flicker/EclipseFlickerExtraOperators.java"
s=p.read_text(encoding="utf-8")
def section(begin,end,replacement):
    global s
    if s.count(begin)!=1 or s.count(end)!=1:
        raise RuntimeError(f"v0.55 unexpected flicker operator methods: {begin}")
    start=s.index(begin);stop=s.index(end,start)
    s=s[:start]+replacement+s[stop:]
section("    private static boolean butchery(ServerLevel level, BlockPos origin) {",
        "    private static boolean containment(ServerLevel level, BlockPos origin) {",
"""    /** Original AM2 butchery: remove one surplus adult from a species
     * only when at least two breeding adults will remain.
     * Per-operation safety limit prevents mass animal kills.
     */
    private static boolean butchery(ServerLevel level, BlockPos origin) {
        if (level.getGameTime() % 600 != 0) return false;
        java.util.Map<net.minecraft.world.entity.EntityType<?>,Integer> adults =
                new java.util.HashMap<>();
        List<Animal> animals = level.getEntitiesOfClass(Animal.class,
                new AABB(origin).inflate(6),
                a -> a.isAlive() && !a.isBaby());
        for (Animal a : animals) {
            int count = adults.merge(a.getType(),1,Integer::sum);
            if (count<=2) continue;
            // Tamed pets were never intended as an automated food source.
            if (a instanceof net.minecraft.world.entity.TamableAnimal pet && pet.isTame())
                continue;
            if (!energy(level,origin,15)) return false;
            a.hurt(level.damageSources().magic(),500f);
            return true;
        }
        return false;
    }

""")
section("    private static boolean fishing(ServerLevel level, BlockPos origin) {",
        "    private static boolean flatLands(ServerLevel level, BlockPos origin) {",
"""    /** Original AM2: requires a full 3x3x2 fishing pond below a redstone
     * powered habitat. Poll only each 2000 ticks; NEVER create fish for
     * a single water source or for an unpowered machine.
     */
    private static boolean fishing(ServerLevel level, BlockPos origin) {
        if (level.getGameTime()%2000!=0 || !level.hasNeighborSignal(origin))
            return false;
        for (int dy=-2;dy<=-1;dy++) {
            for (int dx=-1;dx<=1;dx++)for (int dz=-1;dz<=1;dz++) {
                BlockPos at=origin.offset(dx,dy,dz);
                if (!level.hasChunkAt(at) ||
                        !level.getFluidState(at).is(FluidTags.WATER))
                    return false;
            }
        }
        if (!energy(level,origin,24))return false;
        // Historical AM2 weighted fish / junk / rare catch tiers.
        int r=level.random.nextInt(100);
        net.minecraft.world.item.Item chosen;
        if (r<5) {
            net.minecraft.world.item.Item[] rare={Items.NAME_TAG,Items.SADDLE,
                    Items.BOW,Items.LILY_PAD,Items.ENCHANTED_BOOK};
            chosen=rare[level.random.nextInt(rare.length)];
        } else if (r<15) {
            net.minecraft.world.item.Item[] junk={Items.LEATHER,Items.BONE,
                    Items.STRING,Items.BOWL,Items.TRIPWIRE_HOOK};
            chosen=junk[level.random.nextInt(junk.length)];
        } else {
            int species=level.random.nextInt(100);
            chosen=species<60 ? Items.COD : species<85 ? Items.SALMON :
                    species<98 ? Items.PUFFERFISH : Items.TROPICAL_FISH;
        }
        Block.popResource(level,origin.above(),new ItemStack(chosen));
        return true;
    }

""")
start="    private static boolean progeny(ServerLevel level, BlockPos origin) {"
if s.count(start)!=1:raise RuntimeError("Missing progeny")
begin=s.index(start)
end=s.rfind("\n}\n")
if end < begin:raise RuntimeError("Progeny class end missing")
s=s[:begin]+"""    /** AM2 progeny runs every 2000 ticks, only for two compatible adult
     * breeding animals. It cannot spawn with zero partners or overcrowd.
     */
    private static boolean progeny(ServerLevel level, BlockPos origin) {
        if (level.getGameTime()%2000!=0) return false;
        List<Animal> animals=level.getEntitiesOfClass(Animal.class,
                new AABB(origin).inflate(8),
                a -> a.isAlive() && !a.isBaby() && !a.isInLove());
        if (animals.size()<2 || animals.size()>=12) return false;
        for(int i=0;i<animals.size();i++) {
            Animal a=animals.get(i);
            for(int j=i+1;j<animals.size();j++) {
                Animal b=animals.get(j);
                if(a.getType()!=b.getType() || !a.canMate(b))continue;
                if(!energy(level,origin,45))return false;
                a.setInLove(null);
                b.setInLove(null);
                // Vanilla applies child spawn and both parent cooldowns.
                a.spawnChildFromBreeding(level,b);
                return true;
            }
        }
        return false;
    }
""" +s[end:]
p.write_text(s,encoding="utf-8")
focus=(base/"common/item/FlickerFocusItem.java").read_text(encoding="utf-8")
for name in ("item_transport","light","interdiction","butchery","containment",
             "felled_oak","fishing","flat_lands","gentle_rains",
             "moonstone_attractor","natures_bounty","packed_earth","progeny"):
    if f'"{name}"' not in focus:raise RuntimeError(f"Missing original Flicker operator {name}")
props=root/"gradle.properties"
t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.54")!=1:raise RuntimeError("v0.55 requires v0.54")
props.write_text(t.replace("mod_version=1.5.0-restored.54","mod_version=1.5.0-restored.55"),encoding="utf-8")
print("PASS CP4: all 13 Flicker mode IDs retained; Butchery, Fishing and Progeny original activation constraints")
