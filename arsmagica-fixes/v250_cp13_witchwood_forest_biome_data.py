#!/usr/bin/env python3
"""CP13 v2.50: real separate Witchwood Forest datapack biome.
Original jar am2.world.BiomeWitchwoodForest: water=666226,
grass/foliage=14411493, sky=6724095, wolf and Dryad
weight 5 fixed pack 4, 10 trees/chunk, 10% mega trees.
This patch does NOT YET inject into 1.20.1 noise; v2.51 does.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v250_cp13_witchwood_forest_biome_data.py upstream")
root=Path(sys.argv[1]);dir=root/"src/main/generated/data"
def write(relative,obj):
 p=dir/relative;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("Biome path already exists "+str(p))
 p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
m=lambda id,w,a,b:{"type":id,"weight":w,"minCount":a,"maxCount":b}
creatures=[m("minecraft:sheep",12,4,4),m("minecraft:pig",10,4,4),
 m("minecraft:chicken",10,4,4),m("minecraft:cow",8,4,4),
 m("minecraft:wolf",5,4,4),m("arsmagicalegacy:dryad",5,4,4)]
monsters=[m("minecraft:spider",100,4,4),m("minecraft:zombie",95,4,4),
 m("minecraft:zombie_villager",5,1,1),m("minecraft:skeleton",100,4,4),
 m("minecraft:creeper",100,4,4),m("minecraft:enderman",10,1,4),
 m("minecraft:witch",5,1,1)]
ore=["ore_dirt","ore_gravel","ore_granite_upper","ore_granite_lower",
 "ore_diorite_upper","ore_diorite_lower","ore_andesite_upper","ore_andesite_lower",
 "ore_tuff","ore_coal_upper","ore_coal_lower","ore_iron_upper","ore_iron_middle",
 "ore_iron_small","ore_gold","ore_gold_lower","ore_redstone","ore_redstone_lower",
 "ore_diamond","ore_diamond_large","ore_diamond_buried","ore_lapis","ore_lapis_buried",
 "ore_copper","underwater_magma","disk_sand","disk_clay","disk_gravel"]
biome={
 "has_precipitation":True,"temperature":0.7,"downfall":0.8,
 "effects":{"fog_color":12638463,"sky_color":6724095,
   "water_color":666226,"water_fog_color":666226,
   "grass_color":14411493,"foliage_color":14411493,
   "mood_sound":{"sound":"minecraft:ambient.cave","tick_delay":6000,
                 "block_search_extent":8,"offset":2.0}},
 "carvers":{"air":["minecraft:cave","minecraft:cave_extra_underground",
                   "minecraft:canyon"]},
 "features":[[],
   ["minecraft:lake_lava_underground","minecraft:lake_lava_surface"],
   ["minecraft:amethyst_geode"],
   ["minecraft:monster_room","minecraft:monster_room_deep"],
   [],[],["minecraft:"+x for x in ore],[],
   ["minecraft:spring_water","minecraft:spring_lava"],
   ["minecraft:glow_lichen","minecraft:brown_mushroom_normal",
    "minecraft:red_mushroom_normal","minecraft:patch_pumpkin",
    "minecraft:patch_grass_forest","arsmagicalegacy:witchwood_forest_trees"],
   ["minecraft:freeze_top_layer"]],
 "spawn_costs":{},"spawners":{
  "ambient":[m("minecraft:bat",10,8,8)],
  "axolotls":[],"creature":creatures,"misc":[],"monster":monsters,
  "underground_water_creature":[m("minecraft:glow_squid",10,4,6)],
  "water_ambient":[],"water_creature":[]}
}
write("arsmagicalegacy/worldgen/biome/witchwood_forest.json",biome)
write("arsmagicalegacy/worldgen/placed_feature/witchwood_forest_trees.json",{
 "feature":"arsmagicalegacy:witchwood_mixed_trees",
 "placement":[{"type":"minecraft:count","count":10},
  {"type":"minecraft:in_square"},
  {"type":"minecraft:surface_water_depth_filter","max_water_depth":0},
  {"type":"minecraft:heightmap","heightmap":"OCEAN_FLOOR"},
  {"type":"minecraft:block_predicate_filter",
   "predicate":{"type":"minecraft:would_survive",
    "state":{"Name":"arsmagicalegacy:witchwood_sapling","Properties":{"stage":"0"}}}},
  {"type":"minecraft:biome"}]})
# Existing Forge biome modifiers add Vinteum/Topaz/etc to Overworld tag.
# DO NOT add to 'is_forest' or 'is_spooky': existing generic spawns could
# duplicate the specifically configured original Wolf/Dryad spawn rules.
write("minecraft/tags/worldgen/biome/is_overworld.json",{
 "replace":False,"values":["arsmagicalegacy:witchwood_forest"]})
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.249")!=1:raise RuntimeError("CP13 v2.50 requires v2.49")
p.write_text(s.replace("mod_version=1.5.0-restored.249",
 "mod_version=1.5.0-restored.250"),encoding="utf-8")
print("CP13 v2.50 Witchwood biome data, 5/4 Wolf/Dryad, 10 trees, original colors; injection in v2.51")
