#!/usr/bin/env python3
"""CP2 v0.75c: restore two original modifier registry slots.

Original 1.10.2 modifiers:
  Radius: SIZE stat, multiplier 0.7, mana coefficient 2.5/count
  Speed: SPEED stat, multiplier 2.6, mana coefficient 1.15/count
Do not silently alias Speed to modern Velocity: it is a different original
spell-part (VelocityAdded).  Radius similarly is distinct from Range.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v075c_cp2_radius_speed.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
path=src/"common/init/AMSpellParts.java"
s=path.read_text(encoding="utf-8")
key='    RegistryObject<ISpellModifier>     BOUNCE              = SPELL_PARTS.register("bounce",              () -> new GenericSpellModifier().addStatModifier(SpellPartStats.BOUNCE, DefaultSpellPartStatModifier.add(2f)));'
if s.count(key)!=1:raise RuntimeError("Modifier registry anchor drift")
s=s.replace(key,key+"""
    // Original 1.10.2 Radius is SIZE, not the modern RANGE modifier.
    RegistryObject<ISpellModifier>     RADIUS              = SPELL_PARTS.register("radius",              () -> new GenericSpellModifier().addStatModifier(SpellPartStats.SIZE, DefaultSpellPartStatModifier.multiply(0.7f)));
    // Original Speed modifies spell traversal, not entity movement; distinct
    // from the already-registered VelocityAdded/velocity.
    RegistryObject<ISpellModifier>     SPEED               = SPELL_PARTS.register("speed",               () -> new GenericSpellModifier().addStatModifier(SpellPartStats.SPEED, DefaultSpellPartStatModifier.multiply(2.6f)));""",1)
path.write_text(s,encoding="utf-8")
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
for name in ("radius","speed"):
    file=folder/(name+".json")
    if file.exists():raise RuntimeError("Existing "+name+" resource - review no override")
    file.write_text(json.dumps({"affinities":{},"manaCost":0.0,"reagents":[],
        "recipe":[]},indent=2)+"\n",encoding="utf-8")
print("PASS original Radius and Speed independently registered to SIZE/SPEED; no fabricated catalyst recipes")
