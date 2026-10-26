#!/usr/bin/env python3
"""Static original distinct-modifier definitions."""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: test_v075c_modifiers.py arsmagica-upstream")
root=Path(sys.argv[1])
parts=(root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/AMSpellParts.java").read_text()
assert 'SPELL_PARTS.register("radius"' in parts
assert 'SPELL_PARTS.register("speed"' in parts
assert 'SPELL_PARTS.register("velocity"' in parts
assert 'SpellPartStats.SIZE, DefaultSpellPartStatModifier.multiply(0.7f)' in parts
assert 'SpellPartStats.SPEED, DefaultSpellPartStatModifier.multiply(2.6f)' in parts
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
for name in ("radius","speed"):
    obj=json.loads((folder/(name+".json")).read_text())
    assert obj["recipe"]==[] # unresolved exact altar ingredients, no fabricated recipe
print("PASS Radius, Speed & Velocity distinct; original multiplier anchors intact")
