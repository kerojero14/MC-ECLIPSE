#!/usr/bin/env python3
"""Required 0.62 regression gates; tests may not be suppressed to get green CI."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v062_gametest_runtime.py arsmagica-upstream")
root=Path(sys.argv[1])
skill=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/SkillLearnRitualTest.java").read_text()
key=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseKeystoneInventoryGameTests.java").read_text()
obelisk=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/ObeliskConversionRitualTest.java").read_text()
boss=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java").read_text()
assert 'ShapeGroup.of(parts[0])' in skill
assert 'SpellStack.of(Arrays.copyOfRange(parts,1,parts.length))' in skill
assert 'if (!spell.isValid())' in skill
assert 'spell.cast(player, helper.getLevel(), 0, false, false)' in skill
assert skill.count('@GameTest(template = "empty", batch = BATCH)')==10
assert 'player.moveTo(position.getX()+0.5d,position.getY()+0.5d,position.getZ()+0.5d)' in key
assert key.count('@GameTest(template="empty"')==3
for m in ('lockMenuRespectsInventoryKeys','runeBagIsTheActualStorageAndPersists','realSlotsConsumeNoRunesAndReturnOnClose'):
    assert m in key
assert 'ShapeGroup.of(AMSpellParts.PROJECTILE.get())' in obelisk
assert 'SpellStack.of(AMSpellParts.LIGHT.get())' in obelisk
assert 'SpellStack.of(AMSpellParts.FIRE_DAMAGE.get())' in obelisk
assert '!PURIFICATION_SPELL.isValid() || !CORRUPTION_SPELL.isValid()' in obelisk
assert obelisk.count('@GameTest(template = "corruption_ritual"')==1
assert obelisk.count('@GameTest(template = "purification_ritual"')==1
assert 'Player player = helper.makeMockPlayer();' in boss
assert 'Player player = FakePlayerFactory.getMinecraft(serverlevel);' not in boss
assert 'mod_version=1.5.0-restored.62' in (root/"gradle.properties").read_text()
print("PASS v0.62 10 ritual tests remain mandatory; valid spell construction and real key distance")
