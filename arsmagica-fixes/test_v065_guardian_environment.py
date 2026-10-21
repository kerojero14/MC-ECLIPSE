#!/usr/bin/env python3
"""v0.65 regression: no original guardian ritual predicate weakening."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v065_guardian_environment.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
fixture=(base/"EclipseGuardianDimensionFixtures.java").read_text()
negative=(base/"EclipseGuardianRequirementGameTests.java").read_text()
boss=(base/"BossSpawnTest.java").read_text()
for text in (
    'if(!invoke(level,high,new ItemStack(AMItems.TARMA_ROOT.get()))',
    '!has(level,high,AMEntities.AIR_GUARDIAN.get())',
    'Blocks.COAL_BLOCK.defaultBlockState()',
    'AMBlocks.BLACK_AUREM.get().defaultBlockState()',
    'AMBlocks.GOLD_INLAY.get().defaultBlockState()',
    'RailShape.SOUTH_EAST','RailShape.NORTH_EAST',
    'RailShape.SOUTH_WEST','RailShape.NORTH_WEST',
    'Blocks.FIRE.defaultBlockState()',
    'findAnchor(end,center,PatchouliCompat.ENDER_GUARDIAN_SPAWN_RITUAL)',
    'new ItemStack(Items.ENDER_EYE)',
    'level(helper,Level.NETHER)','level(helper,Level.END)',
    'new TickEvent.PlayerTickEvent('
):assert text in fixture,text
assert fixture.count('AMEntities.AIR_GUARDIAN.get()')>=1
assert fixture.count('AMEntities.ENDER_GUARDIAN.get()')>=1
assert 'new ItemEntity(level,anchor.getX()+0.5,anchor.getY()+0.7,' in fixture
assert negative.count('@GameTest(')==3
for name in ('testFireGuardianSpawnRitual','testAirGuardianSpawnRitual','testEnderGuardianSpawnRitual'):
    assert name+'(GameTestHelper helper)' in boss,name
for key,needle in (
    ('spawn_fire_guardian','arsmagicalegacy:ultrawarm_dimension'),
    ('spawn_air_guardian','"min": 128'),
    ('spawn_ender_guardian','"dimension_type": "minecraft:the_end"')
):
    data=(root/"src/main/generated/data/arsmagicalegacy/arsmagicalegacy/ritual"/(key+".json")).read_text()
    assert needle in data, (key,needle)
assert 'mod_version=1.5.0-restored.65' in (root/"gradle.properties").read_text()
print("PASS v0.65 three historical guardian prerequisites intact with positive and negative GameTests")
