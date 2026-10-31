#!/usr/bin/env python3
"""CP13 v2.62: strict static evidence gate for all original 1.10.2
ore/flower/meteor/Flicker/moonstone/Liquid Essence pool/Witchwood data.

Use AFTER v243-v262 in the full integration workflow. This checks
source and JSON only. It does NOT build Forge, run a dedicated server,
execute a GameTest, or verify in-game worldgen frequencies.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: test_v262_cp13_original_worldgen_source_gate.py upstream")
root=Path(sys.argv[1])
main=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
data=root/"src/main/generated/data/arsmagicalegacy"
def source(rel):return (main/rel).read_text(encoding="utf-8")
def j(rel):return json.loads((data/rel).read_text(encoding="utf-8"))
ore={
 "vinteum_ore":(4,6,10,44),
 "chimerite_ore":(6,8,10,79),
 "topaz_ore":(6,8,10,79)
}
checks={}
checks["v262_version"]="mod_version=1.5.0-restored.262" in (
    root/"gradle.properties").read_text(encoding="utf-8")
checks["original_three_ore_profiles"]=True
for name,(vein,count,lo,hi) in ore.items():
 cfg=j("worldgen/configured_feature/"+name+".json")
 placed=j("worldgen/placed_feature/"+name+".json")
 placements=placed["placement"]
 if (cfg["config"]["size"]!=vein
     or len(cfg["config"]["targets"])!=2
     or cfg["config"]["discard_chance_on_air_exposure"]!=0.
     or placements[0]!={"type":"minecraft:count","count":count}
     or placements[2]["height"]!={"type":"minecraft:uniform",
         "min_inclusive":{"absolute":lo},
         "max_inclusive":{"absolute":hi}}
     or placements[-1]["type"]!="minecraft:biome"):
     checks["original_three_ore_profiles"]=False
checks["five_original_flower_patches_unchanged"]=all(
    j("worldgen/configured_feature/"+n+".json")
       .get("config",{}).get("tries")==64
    for n in ("aum","cerublossom","desert_nova","tarma_root","wakebloom"))
attractor=source("common/level/meteorite/EclipseMoonstoneAttractorNetwork.java")
ops=source("common/block/flicker/EclipseFlickerExtraOperators.java")
meteor=source("common/level/meteorite/EclipseNightMeteorCycle.java")
checks["original_meteor_attraction_128_64_4"]=all(x in attractor for x in (
    "ORIGINAL_RANGE_SQUARED=16384L",
    "ORIGINAL_LANDING_SPAN=4","NORMAL_LANDING_SPAN=64",
    "OPERATION_INTERVAL=100","HEARTBEAT_TTL=201L",
    "FlickerFocusItem.getMode(control)==9",
    "be.getOriginalOperatorSlot().getStackInSlot(0)",
    "control.getItem() instanceof FlickerFocusItem",
    "level.hasNeighborSignal(pos)",
    "Map<ServerLevel,Map<BlockPos,Long>> ACTIVE"))
checks["moonstone_operator_pays_original_10"]=all(x in ops for x in (
    "private static boolean moonstoneAttractor(",
    "energy(level,origin,originalOperationCost(9))",
    ".EclipseMoonstoneAttractorNetwork.pulse(level,origin);"))
checks["meteor_player_or_active_attractor_target"]=all(x in meteor for x in (
    "EclipseMoonstoneAttractorNetwork.nearest(",
    "landingSpan(attractor)","center.getX()+level.random.nextInt(span)-span/2",
    "center.getZ()+level.random.nextInt(span)-span/2",
    "safeNaturalImpact(level,landing)"))
checks["meteor_original_level_night_cooldown"]=all(x in meteor for x in (
    "ORIGINAL_MIN_LEVEL=10","t>14500&&t<21500",
    "ORIGINAL_MIN_COOLDOWN=12000",
    "ORIGINAL_MAX_EXTRA_COOLDOWN=36000",
    "cp13NextMoonstoneMeteor","Config.SERVER.CP13_NIGHT_METEORS.get()"))
checks["meteor_natural_grass_fix_no_builds"]=all(x in meteor for x in (
    "state.is(Blocks.GRASS_BLOCK)","state.is(Blocks.TALL_GRASS)",
    "level.getBlockEntity(p)!=null",
    "state.is(BlockTags.BASE_STONE_OVERWORLD)"))
pool=source("common/level/EclipseEssencePoolFeature.java")
cfg=j("worldgen/configured_feature/essence_pool.json")
placed=j("worldgen/placed_feature/essence_pool.json")
modifier=j("forge/biome_modifier/essence_pool.json")
checks["real_original_2x2_essence_pools_1_in_25"]=all(x in pool for x in (
    "extends Feature<NoneFeatureConfiguration>",
    "ORIGINAL_CHUNK_CHANCE=25",
    "AMBlocks.LIQUID_ESSENCE.get().defaultBlockState()",
    "BlockPos[] footprint={",
    "if(localX<1||localZ<1)return false;",
    "level.getBlockEntity(target)!=null",
    "for(BlockPos target:footprint)"))
checks["original_micro_pool_data_registry"]=(
    cfg=={"type":"arsmagicalegacy:essence_pool","config":{}}
    and placed["placement"][0]=={"type":"minecraft:rarity_filter","chance":25}
    and modifier=={"type":"forge:add_features",
          "biomes":"#minecraft:is_overworld",
          "features":"arsmagicalegacy:essence_pool","step":"lakes"}
    and 'FEATURES.register("essence_pool"' in
        source("common/init/AMFeatures.java"))
huge=j("worldgen/placed_feature/witchwood_rare_giant.json")
huge_modifier=j("forge/biome_modifier/witchwood_rare_giant.json")
checks["original_scattered_huge_witchwood_1_35"]=(
    huge["feature"]=="arsmagicalegacy:witchwood_tree"
    and huge["placement"][0]=={"type":"minecraft:rarity_filter","chance":35}
    and huge_modifier["biomes"]=="#minecraft:is_overworld"
    and huge_modifier["features"]=="arsmagicalegacy:witchwood_rare_giant")
expected={
 "EclipseCP13WitchwoodJournalGameTests.java":9,
 "EclipseCP13MeteorGameTests.java":4,
 "EclipseCP13LostJournalGameTests.java":4,
 "EclipseCP13ForestBiomeGameTests.java":6,
 "EclipseCP13EssenceLakeGameTests.java":4,
 "EclipseCP13OriginalOreGameTests.java":4,
 "EclipseCP13MoonstoneAttractorGameTests.java":5,
 "EclipseCP13OriginalPoolGameTests.java":4,
 "EclipseCP13RareWitchwoodGameTests.java":2
}
actual={}
for name in expected:
 path=main/"test"/name
 actual[name]=path.read_text(encoding="utf-8").count("@GameTest(") if path.is_file() else -1
checks["42_CP13_game_tests_in_forge_main"]=actual==expected and sum(actual.values())==42
result={
 "checkpoint":"CP13 v2.62 SOURCE MILESTONE ONLY",
 "checks":checks,
 "gameTestMethodsDefined":42,
 "gameTestsExecuted":0,
 "forgeJava17BuildVerified":False,
 "dedicatedServerGameTestVerified":False,
 "multiplayerSurvivalVerified":False,
 "releaseJarCreated":False,
 "knownDeviations":[
  "Original meteor entity flight and live client particles not ported (CP14 visual)",
  "Original rare Witchwood giant's conditional Aum under-tree dressing not yet 1:1",
  "Modern flower biome filters not yet compared against all 1.10.2 BiomeDictionary tags",
  "Sunstone lava replacement remains deliberately modernized",
  "Witchwood Forest requires optional TerraBlender to inject into 1.20.1 climate source",
  "Original Lost Journal story text resources absent, only fresh substitute prose",
  "All build and real-worldgen test results unknown",
 ]
}
(root/"cp13_v262_original_worldgen_source_evidence.json").write_text(
    json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[name for name,okay in checks.items() if not okay]
if bad:raise SystemExit("CP13 v2.62 SOURCE GATE FAILED: "+", ".join(bad))
print("PASS CP13 v2.62 STATIC SOURCE gate: original ores, Moonstone Attractor, tiny Essence pools, rare giant; 42 GameTests DECLARED, NONE run.")
