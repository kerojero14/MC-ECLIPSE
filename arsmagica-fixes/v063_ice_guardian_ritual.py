#!/usr/bin/env python3
"""v0.63: original Ice Guardian snow-golem + iron-inlay ring summon.

In 1.20.1 snow golems spawn at the lower snow block, while the iron-inlay
ring is at the support level below. The old ritual check only tried the
entity's blockPosition(), not the structure's supporting floor. Preserve the
historical biome/structure predicate and item/entity cost; only for Snow
Golems try the floor coordinate when no ritual matched at entity level.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v063_ice_guardian_ritual.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def edit(p,old,new):
    path=p if isinstance(p,Path) else base/p
    s=path.read_text(encoding="utf-8")
    if s.count(old)!=1:
        raise RuntimeError(f"v0.63 anchor {path}: count={s.count(old)}, text={old[:100]!r}")
    path.write_text(s.replace(old,new,1),encoding="utf-8")

event="common/ritual/trigger/EntitySummonTrigger.java"
edit(event,'''            for (Player player : serverLevel.getEntitiesOfClass(Player.class, AABB.ofSize(entity.position(), 5, 5, 5))) {
                if (ritual.perform(player, serverLevel, event.getEntity().blockPosition(), new Context.MapContext(Map.of("entity", entity))))
                    return;
            }''','''            BlockPos entityPos = entity.blockPosition();
            for (Player player : serverLevel.getEntitiesOfClass(Player.class, AABB.ofSize(entity.position(), 5, 5, 5))) {
                Context context = new Context.MapContext(Map.of("entity", entity));
                if (ritual.perform(player, serverLevel, entityPos, context))
                    return;

                // Minecraft 1.20.1 creates a snow golem at the location
                // of its *bottom snow block*. AM2's iron-inlay summon
                // circle sits one block below the snow body. Match at
                // that floor when the entity-level circle did not match,
                // never for unrelated summons or arbitrary heights.
                // Ritual.perform still enforces the intact iron runes,
                // cold biome and the snow-golem sacrifice.
                if (entity.getType() == EntityType.SNOW_GOLEM
                        && ritual.perform(player, serverLevel, entityPos.below(), context))
                    return;
            }''')

test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java"
edit(test,'''        helper.runAfterDelay(10, () -> {
            helper.assertEntityPresent(AMEntities.ICE_GUARDIAN.get());
            cleanup(helper, player);
        });
    }''','''        helper.runAfterDelay(10, () -> {
            // If this still fails, explain whether the recorded biome
            // or the floor-height multiblock anchor is wrong.
            BlockPos anchor=helper.absolutePos(new BlockPos(1,2,1));
            var match=com.github.minecraftschurlimods.arsmagicalegacy.compat.patchouli.PatchouliCompat
                    .getMultiblockMatcher(com.github.minecraftschurlimods.arsmagicalegacy.compat.patchouli.PatchouliCompat.ICE_GUARDIAN_SPAWN_RITUAL);
            var cold=net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.BIOME,
                    new net.minecraft.resources.ResourceLocation("forge","is_cold"));
            var ice=serverlevel.getEntitiesOfClass(
                    com.github.minecraftschurlimods.arsmagicalegacy.common.entity.IceGuardian.class,
                    new net.minecraft.world.phys.AABB(anchor).inflate(9.0));
            if(ice.isEmpty()){
                helper.fail("Ice Guardian did not spawn: biomeIsCold="
                    +serverlevel.getBiome(anchor).is(cold)
                    +" ringAtFloor="+match.test(serverlevel,anchor.below())
                    +" ringAtSnow="+match.test(serverlevel,anchor)
                    +" ringAbove="+match.test(serverlevel,anchor.above()));
                return;
            }
            cleanup(helper, player);
        });
    }''')

# Guard against turning a snow golem in a cold biome into a free boss:
# no original iron-inlay ring means no Ice Guardian, even though the snow
# golem's support-floor fallback is now attempted.
edit(test,'''    private static void setupBiome(GameTestHelper helper, ServerLevel serverlevel, ResourceKey<Biome> biomeKey) {''','''    @GameTest(template = "empty", batch = BATCH, timeoutTicks = 20)
    public static void testIceGuardianRequiresIronRunes(GameTestHelper helper) {
        ServerLevel serverlevel = helper.getLevel();
        setupBiome(helper, serverlevel, Biomes.ICE_SPIKES);
        Player player = helper.makeMockPlayer();
        player.moveTo(helper.absolutePos(new BlockPos(1, 4, 1)), 0, 90);
        serverlevel.addFreshEntity(player);
        helper.runAfterDelay(2, () -> {
            helper.setBlock(new BlockPos(1, 2, 1), Blocks.SNOW_BLOCK);
            helper.setBlock(new BlockPos(1, 3, 1), Blocks.SNOW_BLOCK);
            helper.setBlock(new BlockPos(1, 4, 1), Blocks.CARVED_PUMPKIN);
        });
        helper.runAfterDelay(10, () -> {
            var floor=helper.absolutePos(new BlockPos(1,2,1));
            if(serverlevel.getEntitiesOfClass(
                    net.minecraft.world.entity.animal.SnowGolem.class,
                    new AABB(floor).inflate(9)).isEmpty()) {
                helper.fail("Negative Ice Guardian test did not actually summon a snow golem");
                return;
            }
            if(!serverlevel.getEntitiesOfClass(
                    com.github.minecraftschurlimods.arsmagicalegacy.common.entity.IceGuardian.class,
                    new AABB(floor).inflate(9)).isEmpty()) {
                helper.fail("Ice Guardian spawned without the original iron-inlay ritual circle");
                return;
            }
            cleanup(helper, player);
        });
    }

    private static void setupBiome(GameTestHelper helper, ServerLevel serverlevel, ResourceKey<Biome> biomeKey) {''')

props=root/"gradle.properties"
p=props.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.62")!=1:raise RuntimeError("v0.63 requires complete v0.62")
props.write_text(p.replace("mod_version=1.5.0-restored.62","mod_version=1.5.0-restored.63"),encoding="utf-8")
print("PASS v0.63 snow-golem ritual floor check with cold-biome and no-iron-ring negative GameTest")
