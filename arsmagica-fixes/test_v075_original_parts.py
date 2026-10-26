#!/usr/bin/env python3
"""Static CP2 source acceptance: no fake placeholder spells."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v075_original_parts.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
registry=(src/"common/init/AMSpellParts.java").read_text()
parts={"MANA_LINK":"mana_link","ACCELERATE":"accelerate","FREEZE":"freeze",
       "MANA_SHIELD":"mana_shield","APPROPRIATION":"appropriation",
       "RADIUS":"radius","SPEED":"speed"}
for symbol,part in parts.items():
    assert (' '+symbol+' ') in registry,symbol
    assert f'SPELL_PARTS.register("{part}"' in registry,part
link=(src/"common/magic/EclipseManaLink.java").read_text()
for s in ['RANGE_SQUARED=400.0d','activeDonors','UUID','spendDeficit',
          'recipient.distanceToSqr(donor)>RANGE_SQUARED']:
    assert s in link,s
spell=(src/"common/spell/Spell.java").read_text()
assert 'EclipseManaLink.availableExtraMana(caster)' in spell
assert 'EclipseManaLink.spendDeficit(caster,deficit)' in spell
shield=(src/"common/spell/component/EclipseOriginalManaShield.java").read_text()
assert 'event.setAmount(Math.max(0f,event.getAmount()-protectedAmount))' in shield
freeze=(src/"common/spell/component/EclipseOriginalFreeze.java").read_text()
assert 'Blocks.ICE' in freeze and 'Blocks.OBSIDIAN' in freeze and 'Blocks.COBBLESTONE' in freeze
app=(src/"common/spell/component/EclipseOriginalAppropriation.java").read_text()
assert 'target instanceof Player' in app and 'book.remove(KEY)' in app
assert 'if(!server.addFreshEntity(created))' in app
assert 'target.discard()' in app
test=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseOriginalMissingComponentsGameTests.java").read_text()
assert test.count('@GameTest(template="empty"')==5
assert 'mod_version=1.5.0-restored.75' in (root/"gradle.properties").read_text()
print("PASS CP2 v0.75 five real components, two original modifiers, anti-dupe, donor-mana and five Forge tests")
