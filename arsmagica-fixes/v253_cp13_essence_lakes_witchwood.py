#!/usr/bin/env python3
"""CP13 v2.53: restore original WorldGenEssenceLakes *generation
concept* without duplicate liquid-essence registries.
Original AM2WorldDecorator.generateOverworld: random.nextInt(4)==0
in MAGICAL/FOREST biomes attempts WorldGenEssenceLakes, random y<128.
In 1.20.1 use built-in Feature.LAKE with the ALREADY registered
arsmagicalegacy:liquid_essence. Confine this first pass to the new
Witchwood Forest only; other forest/magical biome injection requires
dedicated modpack/claims/grief checks and remains a CP13 follow-up.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v253_cp13_essence_lakes_witchwood.py upstream")
root=Path(sys.argv[1])
data=root/"src/main/generated/data/arsmagicalegacy"
def create(relative,content):
 p=data/relative;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP13 liquid essence feature duplicate: "+str(p))
 p.write_text(json.dumps(content,indent=2)+"\n",encoding="utf-8")
def simple(block,props=None):
 state={"Name":block}
 if props is not None:state["Properties"]=props
 return {"type":"minecraft:simple_state_provider","state":state}
create("worldgen/configured_feature/witchwood_essence_lake.json",{
 "type":"minecraft:lake",
 "config":{
   "fluid":simple("arsmagicalegacy:liquid_essence",{"level":"0"}),
   "barrier":simple("minecraft:stone")
 }})
create("worldgen/placed_feature/witchwood_essence_lake.json",{
 "feature":"arsmagicalegacy:witchwood_essence_lake",
 "placement":[
   {"type":"minecraft:rarity_filter","chance":4},
   {"type":"minecraft:in_square"},
   {"type":"minecraft:height_range","height":{
     "type":"minecraft:uniform",
     "min_inclusive":{"absolute":0},
     "max_inclusive":{"absolute":127}}},
   {"type":"minecraft:biome"}
 ]})
p=data/"worldgen/biome/witchwood_forest.json"
biome=json.loads(p.read_text(encoding="utf-8"))
lakes=biome["features"][1]
if lakes!=["minecraft:lake_lava_underground","minecraft:lake_lava_surface"]:
 raise RuntimeError("CP13 witchwood biome local modification stage drift")
lakes.append("arsmagicalegacy:witchwood_essence_lake")
p.write_text(json.dumps(biome,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.252")!=1:
 raise RuntimeError("CP13 v2.53 must follow v2.52")
p.write_text(s.replace("mod_version=1.5.0-restored.252",
                       "mod_version=1.5.0-restored.253"),encoding="utf-8")
print("CP13 v2.53 real Witchwood Essence Lake configured/placed feature; historical 1/4 chance; only new chunks; not GameTested")
