#!/usr/bin/env python3
"""CP13 v2.43: restore the original Witchwood SMALL tree and 1:10
huge/small forest mix. Proven from user's 1.10.2 original JAR:
BiomeWitchwoodForest.getRandomWorldGenForTrees() returns huge only when
random.nextInt(10)==0; WitchwoodTreeSmall height is 4+nextInt(3).
The 1.20.1 WitchwoodTreeGrower currently returns null for SINGLE
saplings, making them un-growable. This patch fixes that.

As a worldgen compatibility fallback, rare dense Witchwood GROVES
are included in ordinary forest biomes via Forge biome modifiers;
a dedicated climate-placed Witchwood Forest biome is a separate CP13
task. All existing ore, flower, meteorite, forest registrations stay.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v243_cp13_witchwood_small_tree_and_groves.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
grower=base/"common/level/WitchwoodTreeGrower.java"
s=grower.read_text(encoding="utf-8")
old='''    private static final ResourceKey<ConfiguredFeature<?, ?>> WITCHWOOD_TREE = ResourceKey.create(Registries.CONFIGURED_FEATURE, new ResourceLocation(ArsMagicaAPI.MOD_ID, "witchwood_tree"));'''
new='''    private static final ResourceKey<ConfiguredFeature<?, ?>> WITCHWOOD_TREE = ResourceKey.create(Registries.CONFIGURED_FEATURE, new ResourceLocation(ArsMagicaAPI.MOD_ID, "witchwood_tree"));
    private static final ResourceKey<ConfiguredFeature<?, ?>> WITCHWOOD_SMALL = ResourceKey.create(Registries.CONFIGURED_FEATURE, new ResourceLocation(ArsMagicaAPI.MOD_ID, "witchwood_small_tree"));'''
if s.count(old)!=1:raise RuntimeError("Original WitchwoodTreeGrower field drift")
s=s.replace(old,new,1)
old='''    protected ResourceKey<ConfiguredFeature<?, ?>> getConfiguredFeature(RandomSource pRandom, boolean pLargeHive) {
        return null;
    }'''
new='''    protected ResourceKey<ConfiguredFeature<?, ?>> getConfiguredFeature(RandomSource pRandom, boolean pLargeHive) {
        // CP13: one sapling now grows the historical 4–6-block small tree.
        // Four saplings still use WITCHWOOD_TREE via getConfiguredMegaFeature.
        return WITCHWOOD_SMALL;
    }'''
if s.count(old)!=1:raise RuntimeError("Witchwood small sapling anchor drift")
grower.write_text(s.replace(old,new,1),encoding="utf-8")

data=root/"src/main/generated/data/arsmagicalegacy"
def put(path,obj):
 p=data/path;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP13 Witchwood worldgen collision "+str(p))
 p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
log={"type":"minecraft:simple_state_provider","state":{
    "Name":"arsmagicalegacy:witchwood_log","Properties":{"axis":"y"}}}
leaves={"type":"minecraft:simple_state_provider","state":{
    "Name":"arsmagicalegacy:witchwood_leaves",
    "Properties":{"distance":"7","persistent":"false","waterlogged":"false"}}}
put("worldgen/configured_feature/witchwood_small_tree.json",{
 "type":"minecraft:tree","config":{
  "decorators":[],"dirt_provider":{"type":"minecraft:simple_state_provider",
     "state":{"Name":"minecraft:dirt"}},
  "foliage_placer":{"type":"minecraft:blob_foliage_placer","offset":0,"radius":2,
                    "height":3},
  "foliage_provider":leaves,
  "force_dirt":False,"ignore_vines":True,
  "minimum_size":{"type":"minecraft:two_layers_feature_size","limit":1,
     "lower_size":0,"upper_size":1},
  "trunk_placer":{"type":"minecraft:straight_trunk_placer",
                  "base_height":4,"height_rand_a":2,"height_rand_b":0},
  "trunk_provider":log
 }})
survival={"type":"minecraft:block_predicate_filter","predicate":{
    "type":"minecraft:would_survive","state":{
       "Name":"arsmagicalegacy:witchwood_sapling",
       "Properties":{"stage":"0"}}}}
put("worldgen/placed_feature/witchwood_small_tree.json",{
 "feature":"arsmagicalegacy:witchwood_small_tree",
 "placement":[survival]})
# Weighted random selector accepts placed-feature references; 10% giant
# and 90% small matches original BiomeWitchwoodForest.
put("worldgen/configured_feature/witchwood_mixed_trees.json",{
 "type":"minecraft:random_selector",
 "config":{"features":[{"chance":0.1,
    "feature":"arsmagicalegacy:witchwood_tree"}],
    "default":"arsmagicalegacy:witchwood_small_tree"}})
# Safely generate groves in vanilla forest biomes (without requiring
# TerraBlender or forcibly changing all world generators); no dimension
# change, no existing Witchwood forest files overwritten.
put("worldgen/placed_feature/witchwood_grove.json",{
 "feature":"arsmagicalegacy:witchwood_mixed_trees",
 "placement":[
  {"type":"minecraft:rarity_filter","chance":64},
  {"type":"minecraft:count","count":10},
  {"type":"minecraft:in_square"},
  {"type":"minecraft:surface_water_depth_filter","max_water_depth":0},
  {"type":"minecraft:heightmap","heightmap":"OCEAN_FLOOR"},
  survival,
  {"type":"minecraft:biome"}
 ]})
put("forge/biome_modifier/witchwood_grove.json",{
 "type":"forge:add_features",
 "biomes":{"type":"forge:and","values":[
      "#minecraft:is_overworld","#minecraft:is_forest"]},
 "features":"arsmagicalegacy:witchwood_grove",
 "step":"vegetal_decoration"})
# Do NOT register biome duplicate. A Witchwood Forest with its own
# distinct biome ID/climate niche must be integrated later via a
# biome-source hook or optional TerraBlender.
props=root/"gradle.properties";q=props.read_text(encoding="utf-8")
if q.count("mod_version=1.5.0-restored.242")!=1:
 raise RuntimeError("CP13 v2.43 must follow CP12 v2.42")
props.write_text(q.replace("mod_version=1.5.0-restored.242",
                           "mod_version=1.5.0-restored.243"),encoding="utf-8")
print("CP13 v2.43: small Witchwood single sapling growth and 10% huge grove generation; no Forge test run")
