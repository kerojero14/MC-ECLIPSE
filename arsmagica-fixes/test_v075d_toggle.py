#!/usr/bin/env python3
"""CP2 real Toggle state, no free recurring casts."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v075d_toggle.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
s=(base/"common/spell/shape/EclipseOriginalToggle.java").read_text()
t=(base/"common/handler/TickHandler.java").read_text()
reg=(base/"common/init/AMSpellParts.java").read_text()
for marker in ('getBoolean(ACTIVE)','putBoolean(ACTIVE,enable)',
               'spells.invoke(spell,player,null,player.level()',
               'mana.decreaseMana(player,cost,true)',
               'burnout.increaseBurnout(player,fatigue)',
               'if(!result.isSuccess())','MAX_ACTIVE=4',
               'player.tickCount%20!=0'):
    assert marker in s,marker
assert 'EclipseOriginalToggle.tick(player);' in t
assert 'SPELL_PARTS.register("toggle"' in reg
print("PASS Toggle state, finite mana/burnout cost and server tick hookup")
