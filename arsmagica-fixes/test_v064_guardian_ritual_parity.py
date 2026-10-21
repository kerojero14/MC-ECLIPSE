#!/usr/bin/env python3
"""v0.64: guard original dimension/altitude constraints, all six required GameTests."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v064_guardian_ritual_parity.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
boss=(p/"BossSpawnTest.java").read_text()
fixtures=(p/"EclipseGuardianDimensionFixtures.java").read_text()
negative=(p/"EclipseGuardianRequirementGameTests.java").read_text()
for n in ("Fire","Air","Ender"):
    assert f'test{n}GuardianSpawnRitual(GameTestHelper helper)' in boss
    assert f'EclipseGuardianDimensionFixtures.{n.lower()}(helper);' in boss
    assert f'test{n}GuardianSpawnRitual(GameTestHelper helper)' in boss
for id in ("fire_guardian_spawn_test","air_guardian_spawn_test","ender_guardian_spawn_test"):
    assert f'template = "{id}", batch = BATCH, timeoutTicks = 40, required = true' in boss
    assert f'template="{id}",batch="eclipse_guardian_negative",timeoutTicks=30' in negative
assert 'FakePlayerFactory.get(level,' in fixtures
assert 'new TickEvent.PlayerTickEvent(' in fixtures
assert 'serverlevel.getEntities' not in fixtures
assert 'getMultiblockMatcher(ritual)' in fixtures
assert 'PatchouliCompat.FIRE_GUARDIAN_SPAWN_RITUAL' in fixtures
assert 'PatchouliCompat.AIR_GUARDIAN_SPAWN_RITUAL' in fixtures
assert 'PatchouliCompat.ENDER_GUARDIAN_SPAWN_RITUAL' in fixtures
assert 'level(helper,Level.NETHER)' in fixtures
assert 'level(helper,Level.END)' in fixtures
assert 'Math.max(133,floor.getY()+12)' in fixtures
assert 'new ItemStack(AMItems.TARMA_ROOT.get())' in fixtures
assert 'new ItemStack(Items.ENDER_EYE)' in fixtures
assert 'getEssenceForAffinity(Affinity.WATER)' in fixtures
assert negative.count('@GameTest(')==3
assert 'fireNeedsUltrawarm' in negative
assert 'airNeedsAltitude128' in negative
assert 'enderNeedsTheEnd' in negative
rituals=root/"src/main/generated/data/arsmagicalegacy/arsmagicalegacy/ritual"
for name,condition in (("spawn_fire_guardian","ultrawarm_dimension"),
                       ("spawn_air_guardian",'"min": 128'),
                       ("spawn_ender_guardian",'"dimension_type": "minecraft:the_end"')):
    assert condition in (rituals/(name+".json")).read_text()
assert 'mod_version=1.5.0-restored.64' in (root/"gradle.properties").read_text()
print("PASS v0.64: three real-dimension guardian positives and three anti-bypass negatives")
