#!/usr/bin/env python3
"""CP13 v2.52 source-level gate, NOT a Minecraft / Forge game-test result.
Verifies full standalone Witchwood biome, original colors, fixed Wolf/
Dryad group4 weight5, all 11 generation stages, 10 trees / 10% huge,
real OPTIONAL TerraBlender Overworld Region registration, original
Forge ore tag and 23 CP13 game-test declarations in main source set.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v252_cp13_forest_biome_source_gate.py upstream")
root=Path(sys.argv[1]);pkg="com/github/minecraftschurlimods/arsmagicalegacy"
src=root/"src/main/java"/pkg
data=root/"src/main/generated/data"
def code(rel):return (src/rel).read_text(encoding="utf-8")
def js(rel):return json.loads((data/rel).read_text(encoding="utf-8"))
forest=js("arsmagicalegacy/worldgen/biome/witchwood_forest.json")
placed=js("arsmagicalegacy/worldgen/placed_feature/witchwood_forest_trees.json")
mixed=js("arsmagicalegacy/worldgen/configured_feature/witchwood_mixed_trees.json")
overworld=js("minecraft/tags/worldgen/biome/is_overworld.json")
region=code("common/level/EclipseWitchwoodForestRegion.java")
bridge=code("common/level/EclipseWitchwoodForestIntegration.java")
rootmain=code("ArsMagicaLegacy.java")
gradle=(root/"build.gradle.kts").read_text(encoding="utf-8")
modtoml=(root/"src/main/resources/META-INF/mods.toml").read_text(encoding="utf-8")
byid={s["type"]:s for s in forest["spawners"]["creature"]}
tcase={
 "EclipseCP13WitchwoodJournalGameTests.java":9,
 "EclipseCP13MeteorGameTests.java":4,
 "EclipseCP13LostJournalGameTests.java":4,
 "EclipseCP13ForestBiomeGameTests.java":6,
}
defined={}
for name in tcase:
 p=src/"test"/name
 defined[name]=p.read_text(encoding="utf-8").count("@GameTest(") if p.exists() else -1
checks={
 "cp13_v252_version":"mod_version=1.5.0-restored.252" in
                     (root/"gradle.properties").read_text(encoding="utf-8"),
 "biome_original_three_colors":all(
    forest["effects"][k]==v for k,v in (
    ("water_color",666226),("grass_color",14411493),
    ("foliage_color",14411493),("sky_color",6724095))),
 "biome_11_generation_steps":len(forest["features"])==11,
 "no_missing_standard_ore_stages":len(forest["features"][6])>=28,
 "original_wolf_pack_weight5_fixed4":byid.get("minecraft:wolf")=={
    "type":"minecraft:wolf","weight":5,"minCount":4,"maxCount":4},
 "original_dryad_pack_weight5_fixed4":byid.get("arsmagicalegacy:dryad")=={
    "type":"arsmagicalegacy:dryad","weight":5,"minCount":4,"maxCount":4},
 "10_trees_per_forest_chunk":forest["features"][9].count(
    "arsmagicalegacy:witchwood_forest_trees")==1
    and placed["placement"][0]=={"type":"minecraft:count","count":10},
 "10pct_huge_Witchwood":mixed["config"]["features"][0]["chance"]==0.1
    and placed["feature"]=="arsmagicalegacy:witchwood_mixed_trees",
 "overworld_ore_biome_tag_without_spawn_duplication":
     overworld=={"replace":False,"values":["arsmagicalegacy:witchwood_forest"]}
     and not (data/"minecraft/tags/worldgen/biome/is_forest.json").exists(),
 "real_1_20_1_TerraBlender_climate_region":all(t in region for t in (
     "RegionType.OVERWORLD","VanillaParameterOverlayBuilder",
     "new ParameterPointListBuilder()",
     "REGION_WEIGHT=2","WITCHWOOD_FOREST",
     "overlay.build().forEach(mapper::accept)")),
 "optional_no_forced_compat_load":
     'isLoaded("terrablender")' in rootmain
     and "EclipseWitchwoodForestIntegration::setup" in rootmain
     and "event.enqueueWork(()->Regions.register(" in bridge,
 "modrinth_terrrablender_forge_1_20_1_deobf":
     'modAPI(fg.deobf("maven.modrinth:kkmrDlKT:zGconCHG"))' in gradle
     and 'runtimeMod(fg.deobf("maven.modrinth:kkmrDlKT:zGconCHG"))' in gradle,
 "TerraBlender_optional_mod_toml":
     'modId = "terrablender"' in modtoml
     and "mandatory = false" in modtoml.split('modId = "terrablender"',1)[1][:100],
 "23_CP13_tests_defined_but_not_ran":
     defined==tcase and sum(defined.values())==23,
}
result={"checkpoint":"CP13 PARTIAL v2.52, true Witchwood Forest source",
 "status":"STATIC SOURCE CHECK ONLY – Forge compile / in-game worldgen UNTESTED",
 "optionalWorldgenDependency":"TerraBlender Forge 1.20.1-3.0.1.10",
 "withoutTerraBlender":"Existing CP13 Witchwood groves remain; dedicated biome not in overworld noise",
 "withTerraBlender":"Registered Overworld region, new chunks must be tested",
 "originalJarColors":{"water":666226,"grass":14411493,"foliage":14411493,"sky":6724095},
 "gameTestsDefined":23,"gameTestsExecuted":0,"forgeBuildVerified":False,
 "checks":checks}
(root/"cp13_v252_biome_source_evidence.json").write_text(
    json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("CP13 v2.52 SOURCE FAIL: "+", ".join(bad))
print("CP13 source-only biome check PASSED; 23 Forge tests DECLARED, ZERO executed.")
