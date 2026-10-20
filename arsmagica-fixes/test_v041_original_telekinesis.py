#!/usr/bin/env python3
"""v0.41 regression: original item+XP Telekinesis is not a no-op."""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: test_v041_original_telekinesis.py checkout")
root=Path(sys.argv[1])
file=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/spell/component/Telekinesis.java"
s=file.read_text(encoding="utf-8")
required=("instanceof ItemEntity", "instanceof ExperienceOrb", "entity.tickCount < 20",
          "center.x - 16", "center.y - 3", "center.x + 16", "center.y + 3",
          "direction.scale(0.15d)", "entity.push(impulse.x, impulse.y, impulse.z)",
          "pullDrops(caster, level, target.getLocation())", "if (level.isClientSide())")
for needle in required:
    assert needle in s, f"AM2 Telekinesis behavior missing: {needle}"
assert s.count("pullDrops(caster, level, target.getLocation())")==2
assert s.count("return SpellCastResult.EFFECT_FAILED;")==0
assert "mod_version=1.5.0-restored.41" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS v0.41: original AM2 Telekinesis item/XP collection and duration-compatible server behavior")
