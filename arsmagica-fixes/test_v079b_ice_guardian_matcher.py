#!/usr/bin/env python3
"""CP3 Ice Guardian preserves strict original ring and negative checks."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v079b_ice_guardian_matcher.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
s=(base/"common/ritual/requirement/EclipseIceGuardianInlay.java").read_text()
r=(base/"common/ritual/requirement/RitualStructureRequirement.java").read_text()
b=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java").read_text()
for x in ("AMBlocks.IRON_INLAY.get()","state.getValue(InlayBlock.SHAPE)!=shape",
          "for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++)",
          "RailShape.NORTH_SOUTH","RailShape.EAST_WEST",
          "RailShape.NORTH_EAST","RailShape.NORTH_WEST",
          "RailShape.SOUTH_EAST","RailShape.SOUTH_WEST"):
    assert x in s,x
assert "PatchouliCompat.ICE_GUARDIAN_SPAWN_RITUAL" in r
assert "return false;" in r
assert "EclipseIceGuardianInlay.matches(serverlevel,inlayCenter)" in b
assert "testIceGuardianRequiresIronRunes" in b
v=json.loads((root/"src/main/generated/data/arsmagicalegacy/arsmagicalegacy/ritual/spawn_ice_guardian.json").read_text())
assert any(x["type"]=="arsmagicalegacy:structure" for x in v["requirements"])
assert any(x["type"]=="arsmagicalegacy:biome" for x in v["requirements"])
print("PASS strict 8-iron-inlay and cold-biome Ice Guardian ritual unchanged")
