#!/usr/bin/env python3
"""CP13 v2.61: Rare huge Witchwood outside the named forest.
AM2WorldDecorator.generateOverworld original:
  nextInt(35)==0 -> WitchwoodTreeHuge, then AM2FlowerGen(aum)
  around the resulting tree (conditional). This restores the
  1-in-35 huge Witchwood feature in general Overworld biomes.
The exact conditional Aum-around-tree follow-up is still open;
do NOT conflate this with 100% Aum decoration in a forest.
Existing v243 forest groves and v250 special forest still work.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v261_cp13_rare_original_witchwood_giants.py upstream")
root=Path(sys.argv[1]);data=root/"src/main/generated/data/arsmagicalegacy"
def write(rel,content):
 p=data/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP13 rare Witchwood duplicate: "+rel)
 p.write_text(json.dumps(content,indent=2)+"\n",encoding="utf-8")
write("worldgen/placed_feature/witchwood_rare_giant.json",{
 "feature":"arsmagicalegacy:witchwood_tree",
 "placement":[
  {"type":"minecraft:rarity_filter","chance":35},
  {"type":"minecraft:in_square"},
  {"type":"minecraft:surface_water_depth_filter","max_water_depth":0},
  {"type":"minecraft:heightmap","heightmap":"OCEAN_FLOOR"},
  {"type":"minecraft:block_predicate_filter","predicate":{
     "type":"minecraft:would_survive","state":{
       "Name":"arsmagicalegacy:witchwood_sapling",
       "Properties":{"stage":"0"}}}},
  {"type":"minecraft:biome"}
 ]})
write("forge/biome_modifier/witchwood_rare_giant.json",{
 "type":"forge:add_features",
 "biomes":"#minecraft:is_overworld",
 "features":"arsmagicalegacy:witchwood_rare_giant",
 "step":"vegetal_decoration"
})
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.260")!=1:
 raise RuntimeError("CP13 v2.61 must follow v2.60")
p.write_text(s.replace("mod_version=1.5.0-restored.260",
                       "mod_version=1.5.0-restored.261"),encoding="utf-8")
print("CP13 v2.61: original one-in-35 huge Witchwood attempt in overworld; conditional Aum tree dressing still open")
