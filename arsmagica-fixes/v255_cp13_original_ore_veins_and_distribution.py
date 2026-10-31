#!/usr/bin/env python3
"""CP13 v2.55: exact original Vinteum, Chimerite and Blue Topaz
vein size, attempts per chunk, and Y range from the USER'S AM2 1.10.2
am2.world.AM2WorldDecorator bytecode (javap -c -p):
 VINTEUM: cluster 4; 6 attempts/chunk Y=[10,45)
 CHIMERITE: cluster 6; 8 attempts/chunk Y=[10,80)
 BLUETOPAZ: cluster 6; 8 attempts/chunk Y=[10,80).
Keep existing Forge biome modifiers and both stone/deepslate targets,
no new ore IDs. Nether Sunstone 1.20.1 generator remains deliberate
dimension-specific modernization; original replacement was lava.
Existing five flower random_patch features each have 64 tries,
matching old AM2FlowerGen; do NOT multiply flora without in-game audit.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v255_cp13_original_ore_veins_and_distribution.py upstream")
root=Path(sys.argv[1]);directory=root/"src/main/generated/data/arsmagicalegacy/worldgen"
ore={
 "vinteum_ore":{"vein":4,"attempts":6,"low":10,"high":44,
               "beforeVein":10,"beforeAttempts":8},
 "chimerite_ore":{"vein":6,"attempts":8,"low":10,"high":79,
                  "beforeVein":7,"beforeAttempts":6},
 "topaz_ore":{"vein":6,"attempts":8,"low":10,"high":79,
              "beforeVein":4,"beforeAttempts":7}
}
for name,target in ore.items():
 cfg=directory/"configured_feature"/(name+".json")
 data=json.loads(cfg.read_text(encoding="utf-8"))
 if data.get("type")!="minecraft:ore" or data["config"]["size"]!=target["beforeVein"]:
  raise RuntimeError("Original ore configured source drift: "+name)
 if len(data["config"].get("targets",[]))!=2:
  raise RuntimeError("Original ore target-set (stone/deepslate) drift: "+name)
 data["config"]["size"]=target["vein"]
 # Topaz previously discarded up to half the ore on air exposure, which
 # conflicts with original 1.10.2 stone-vein behavior.
 data["config"]["discard_chance_on_air_exposure"]=0.
 cfg.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
 placed=directory/"placed_feature"/(name+".json")
 data=json.loads(placed.read_text(encoding="utf-8"))
 old=data["placement"]
 if old[0]!={"type":"minecraft:count","count":target["beforeAttempts"]}:
  raise RuntimeError("Original ore placed count drift: "+name)
 if not any(p.get("type")=="minecraft:biome" for p in old):
  raise RuntimeError("Original ore biome guard missing: "+name)
 data["placement"]=[
   {"type":"minecraft:count","count":target["attempts"]},
   {"type":"minecraft:in_square"},
   {"type":"minecraft:height_range","height":{
      "type":"minecraft:uniform",
      "min_inclusive":{"absolute":target["low"]},
      "max_inclusive":{"absolute":target["high"]}
   }},
   {"type":"minecraft:biome"}
 ]
 placed.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
# Cross-check all 5 historical flora patches, preventing duplicate
# names/registers. Some are modern extras and remain rare by design.
for name in ("aum","cerublossom","desert_nova","tarma_root","wakebloom"):
 p=directory/"configured_feature"/(name+".json")
 data=json.loads(p.read_text(encoding="utf-8"))
 if data.get("type")!="minecraft:random_patch" or data["config"]["tries"]!=64:
  raise RuntimeError("CP13 expected one original 64-try flower patch: "+name)
 placed=directory/"placed_feature"/(name+".json")
 if not placed.exists():raise RuntimeError("Flower placement missing "+name)
 props=directory.parent.parent/"placeholder"  # no write: inspect only
version=root/"gradle.properties";text=version.read_text(encoding="utf-8")
if text.count("mod_version=1.5.0-restored.254")!=1:
 raise RuntimeError("CP13 v2.55 follows v2.54")
version.write_text(text.replace("mod_version=1.5.0-restored.254",
"mod_version=1.5.0-restored.255"),encoding="utf-8")
print("CP13 v2.55: original exact ore vein sizes+counts+Y ranges, 5 modern flower patches verified; SOURCE ONLY")
