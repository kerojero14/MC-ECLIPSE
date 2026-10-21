#!/usr/bin/env python3
"""v0.63 original snow-golem ritual invariants and no-free-boss regression."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v063_ice_guardian_ritual.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
trigger=(base/"common/ritual/trigger/EntitySummonTrigger.java").read_text()
test=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java").read_text()
assert 'BlockPos entityPos = entity.blockPosition()' in trigger
assert 'ritual.perform(player, serverLevel, entityPos, context)' in trigger
assert 'entity.getType() == EntityType.SNOW_GOLEM' in trigger
assert 'ritual.perform(player, serverLevel, entityPos.below(), context)' in trigger
assert trigger.index('ritual.perform(player, serverLevel, entityPos, context)')<trigger.index('ritual.perform(player, serverLevel, entityPos.below(), context)')
assert 'predicate.matches(serverLevel, Vec3.atCenterOf(entity.blockPosition()), entity)' in trigger
assert 'Context context = new Context.MapContext(Map.of("entity", entity))' in trigger
assert 'entity.kill();' in trigger
assert 'return PatchouliCompat.getMultiblockMatcher(structure).test(level, pos);' in (base/"common/ritual/requirement/RitualStructureRequirement.java").read_text()
assert 'return biome().contains(level.getBiome(pos));' in (base/"common/ritual/requirement/BiomeRequirement.java").read_text()
assert 'testIceGuardianSpawnRitual(GameTestHelper helper)' in test
assert 'testIceGuardianRequiresIronRunes(GameTestHelper helper)' in test
assert 'Ice Guardian spawned without the original iron-inlay ritual circle' in test
assert 'biomeIsCold=' in test and 'ringAtFloor=' in test and 'ringAtSnow=' in test
assert 'serverlevel.getEntitiesOfClass(' in test
assert test.count('@GameTest(')>=11
assert 'mod_version=1.5.0-restored.63' in (root/"gradle.properties").read_text()
print("PASS v0.63 original snow-golem ritual and cold-biome/no-inlay negative GameTest")
