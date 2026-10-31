#!/usr/bin/env python3
"""CP13 v2.54 source-level acceptance only. No Forge build executed.
Test real Witchwood biome data, 1/10 giant Witchwood trees,
original Wolf/Dryad 5/4 spawn weights, optional TerraBlender region,
historical 1/4 Liquid Essence Lake attempts in the new forest,
and all 27 main-source CP13 Forge GameTest declarations.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v254_cp13_witchwood_worldgen_source_gate.py upstream")
root=Path(sys.argv[1]);data=root/"src/main/generated/data"
pkg=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def js(rel):return json.loads((data/rel).read_text(encoding="utf-8"))
def src(rel):return (pkg/rel).read_text(encoding="utf-8")
biome=js("arsmagicalegacy/worldgen/biome/witchwood_forest.json")
big=js("arsmagicalegacy/worldgen/configured_feature/witchwood_mixed_trees.json")
trees=js("arsmagicalegacy/worldgen/placed_feature/witchwood_forest_trees.json")
lake=js("arsmagicalegacy/worldgen/configured_feature/witchwood_essence_lake.json")
placement=js("arsmagicalegacy/worldgen/placed_feature/witchwood_essence_lake.json")
overworld=js("minecraft/tags/worldgen/biome/is_overworld.json")
modtoml=(root/"src/main/resources/META-INF/mods.toml").read_text(encoding="utf-8")
gradle=(root/"build.gradle.kts").read_text(encoding="utf-8")
srcTests={
 "EclipseCP13WitchwoodJournalGameTests.java":9,
 "EclipseCP13MeteorGameTests.java":4,
 "EclipseCP13LostJournalGameTests.java":4,
 "EclipseCP13ForestBiomeGameTests.java":6,
 "EclipseCP13EssenceLakeGameTests.java":4
}
counts={}
for name in srcTests:
 p=pkg/"test"/name
 counts[name]=p.read_text(encoding="utf-8").count("@GameTest(") if p.exists() else -1
packs={m["type"]:m for m in biome["spawners"]["creature"]}
checks={
 "version_254":"mod_version=1.5.0-restored.254" in
                (root/"gradle.properties").read_text(encoding="utf-8"),
 "biome_11_stages":len(biome["features"])==11,
 "historical_grass_water_sky_colors":
    biome["effects"]["water_color"]==666226
    and biome["effects"]["grass_color"]==14411493
    and biome["effects"]["foliage_color"]==14411493
    and biome["effects"]["sky_color"]==6724095,
 "historical_exact_packs":all(
    packs[who]=={"type":who,"weight":5,"minCount":4,"maxCount":4}
    for who in ("minecraft:wolf","arsmagicalegacy:dryad")),
 "ten_trees_per_chunk_and_one_tenth_mega":
    trees["feature"]=="arsmagicalegacy:witchwood_mixed_trees"
    and trees["placement"][0]=={"type":"minecraft:count","count":10}
    and big["config"]["features"][0]["chance"]==0.1,
 "existing_ore_biome_tag_not_duplicate_registration":
    overworld["values"]==["arsmagicalegacy:witchwood_forest"]
    and overworld["replace"] is False,
 "new_liquid_essence_lake_reuses_block":
    lake["type"]=="minecraft:lake"
    and lake["config"]["fluid"]["state"]["Name"]=="arsmagicalegacy:liquid_essence",
 "original_lake_rarity_1_in_4":
    placement["placement"][0]=={"type":"minecraft:rarity_filter","chance":4}
    and placement["feature"]=="arsmagicalegacy:witchwood_essence_lake",
 "lake_added_to_1_20_1_local_modifications":
    biome["features"][1].count("arsmagicalegacy:witchwood_essence_lake")==1,
 "TerraBlender_real_climate_region":
    all(t in src("common/level/EclipseWitchwoodForestRegion.java") for t in (
      "RegionType.OVERWORLD",
      "new VanillaParameterOverlayBuilder()",
      "new ParameterPointListBuilder()",
      "REGION_WEIGHT=2",
      "overlay.build().forEach(mapper::accept);")),
 "TerraBlender_optional_compat":
    'isLoaded("terrablender")' in src("ArsMagicaLegacy.java")
    and 'modId = "terrablender"' in modtoml
    and "mandatory = false" in modtoml.split('modId = "terrablender"',1)[1][:120],
 "TerraBlender_1_20_1_dependency_not_bundled":
    'modAPI(fg.deobf("maven.modrinth:kkmrDlKT:zGconCHG"))' in gradle
    and 'runtimeMod(fg.deobf("maven.modrinth:kkmrDlKT:zGconCHG"))' in gradle
    and 'include(fg.deobf("maven.modrinth:kkmrDlKT' not in gradle,
 "27_CP13_methods_defined_in_Forge_main":counts==srcTests
    and sum(counts.values())==27
}
report={
 "checkpoint":"CP13 v2.54 – SOURCE MILESTONE, RUNTIME NOT VERIFIED",
 "sourceChecks":checks,
 "cp13ForgeGameTestsDefined":27,
 "cp13ForgeGameTestsExecuted":0,
 "forgeJava17BuildSucceeded":False,
 "realNewChunksObserved":False,
 "requiredForNaturalBiome":"TerraBlender Forge 1.20.1-3.0.1.10 (optional); without it CP13 forest groves remain",
 "remaining":[
   "Actual runGameTestServer 27 tests with Java17 and Forge 47.4.10",
   "Test biome locate/new chunks with TerraBlender ON and OFF",
   "Original lake geometry, other Forest/MAGICAL biome spawning and client visuals",
   "Exact ore/flower spawning rates, structure/dungeon/ritual tests",
   "Moonstone Attractor and meteor flight animation; actual 2-player playtest"
 ]
}
(root/"cp13_v254_worldgen_evidence.json").write_text(
 json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("CP13 v2.54 source gate FAILED: "+", ".join(bad))
print("CP13 source gate PASSED (if executed): 27 GameTests DEFINED, 0 run; no playable JAR.")
