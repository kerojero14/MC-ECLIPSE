#!/usr/bin/env python3
"""Guard Ice Guardian positive and negative world rituals."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v077b_ice_ritual.py arsmagica-upstream")
root=Path(sys.argv[1])
data=root/"src/main/generated/data/arsmagicalegacy"
ritual=json.loads((data/"arsmagicalegacy/ritual/spawn_ice_guardian.json").read_text())
req=[r for r in ritual["requirements"] if r["type"]=="arsmagicalegacy:biome"]
assert len(req)==1 and req[0]["biome"]=="#arsmagicalegacy:original_ice_guardian_cold"
tag=json.loads((data/"tags/worldgen/biome/original_ice_guardian_cold.json").read_text())
assert "minecraft:ice_spikes" in tag["values"]
assert {"id":"#forge:is_cold","required":False} in tag["values"]
src=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java").read_text()
for c in ("INLAY.get()","inlayCenter.offset(dx,0,dz)","fillBiomesFromNoise",
          "testIceGuardianRequiresIronRunes","testIceGuardianSpawnRitual",
          "serverlevel.setBlock(inlayCenter,Blocks.AIR.defaultBlockState(),2)",
          "setValue(com.github.minecraftschurlimods.arsmagicalegacy.common.block.InlayBlock.SHAPE,shape),18"):
    assert c in src,c
print("PASS CP3 Ice Guardian original ring+cold tag positive and iron-free negative test preserved")
