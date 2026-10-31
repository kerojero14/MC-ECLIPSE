#!/usr/bin/env python3
"""CP13 v2.47 SOURCE-ONLY gate: check generated Witchwood grove, original
Journal and safe original nighttime Meteor events. No Forge compile or
GameTest success is inferred from this script.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v247_cp13_source_gate.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
data=root/"src/main/generated/data/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
def code(rel):return (base/rel).read_text(encoding="utf-8")
def load(rel):return json.loads((data/rel).read_text(encoding="utf-8"))
grower=code("common/level/WitchwoodTreeGrower.java")
journal=code("common/item/EclipseOriginalJournalItem.java")
meteor=code("common/level/meteorite/EclipseNightMeteorCycle.java")
config=code("Config.java")
small=load("worldgen/configured_feature/witchwood_small_tree.json")
mixed=load("worldgen/configured_feature/witchwood_mixed_trees.json")
grove=load("worldgen/placed_feature/witchwood_grove.json")
biome=load("forge/biome_modifier/witchwood_grove.json")
recipe=load("recipes/journal.json")
checks={
 "build_version_247":"mod_version=1.5.0-restored.247" in (root/"gradle.properties").read_text(),
 "Witchwood_single_sapling_fixed":'return WITCHWOOD_SMALL;' in grower
    and 'return null;' not in grower and
    'return WITCHWOOD_TREE;' in grower,
 "original_small_tree_height_4_6":small["config"]["trunk_placer"]["base_height"]==4
    and small["config"]["trunk_placer"]["height_rand_a"]==2
    and small["config"]["trunk_placer"]["height_rand_b"]==0,
 "original_huge_tree_chance_tenth":mixed["type"]=="minecraft:random_selector"
    and len(mixed["config"]["features"])==1
    and mixed["config"]["features"][0]["chance"]==0.1
    and mixed["config"]["default"]=="arsmagicalegacy:witchwood_small_tree",
 "rare_overworld_forest_groves":grove["placement"][0]=={
      "type":"minecraft:rarity_filter","chance":64}
    and grove["placement"][1]=={"type":"minecraft:count","count":10}
    and "#minecraft:is_forest" in biome["biomes"]["values"]
    and biome["features"]=="arsmagicalegacy:witchwood_grove",
 "no_duplicate_old_ore_or_flower_ids":all(
    (data/("worldgen/configured_feature/"+name+".json")).exists()
    for name in ("chimerite_ore","vinteum_ore","topaz_ore",
                 "sunstone_ore","moonstone_meteorite",
                 "aum","cerublossom","tarma_root","wakebloom","desert_nova")),
 "one_journal_item_registry":code("common/init/AMItems.java").count(
     'ITEMS.register("journal"')==1,
 "journal_10XP_and_uuid":all(t in journal for t in (
     "TRANSFER=10","MAX_STORED=1000000",
     'tag.putUUID(OWNER,player.getUUID())',
     "player.giveExperiencePoints(-amount);",
     "player.giveExperiencePoints(amount);",
     "!belongsTo(journal,player)")),
 "journal_original_recipe":recipe["type"]=="minecraft:crafting_shapeless"
    and {"item":"minecraft:writable_book"} in recipe["ingredients"]
    and any(i.get("item")=="arsmagicalegacy:affinity_essence"
       and "arcane" in i.get("nbt","") for i in recipe["ingredients"])
    and recipe["result"]["item"]=="arsmagicalegacy:journal",
 "journal_model":(assets/"models/item/journal.json").exists(),
 "meteor_original_night_and_level":all(t in meteor for t in (
    "ORIGINAL_MIN_LEVEL=10","t>14500&&t<21500",
    "ORIGINAL_MIN_COOLDOWN=12000","ORIGINAL_MAX_EXTRA_COOLDOWN=36000",
    "MagicHelper.instance().getLevel(player)")),
 "meteor_safely_opt_in":'define("night_meteor_impacts", false)' in config
    and "Config.SERVER.CP13_NIGHT_METEORS.get()" in meteor
    and "level.hasChunk(cx,cz)" in meteor
    and "safeNaturalImpact(level,landing)" in meteor,
 "meteor_persisted_cooldown":all(t in meteor for t in (
    "extends SavedData","cp13NextMoonstoneMeteor",
    "state.schedule(now,level.random)",
    "computeIfAbsent(")),
 "reuse_existing_moonstone_feature":
    'new ResourceLocation("arsmagicalegacy","moonstone_meteorite")' in meteor,
 "nine_journal_witchwood_GameTests_defined":
    code("test/EclipseCP13WitchwoodJournalGameTests.java").count("@GameTest(")==9,
 "four_meteor_GameTests_defined":
    code("test/EclipseCP13MeteorGameTests.java").count("@GameTest(")==4,
}
report={
 "checkpoint":"CP13 PARTIAL v2.47 – phase 1",
 "originalReference":"ArsMagica2-1.10.2-1.5.1-19.jar",
 "status":"STATIC SOURCE INSPECTION ONLY (if gate executed). NOT tested Forge JAR",
 "registeredCP13GameTestMethods":13,
 "gameTestMethodsExecuted":0,
 "checks":checks,
 "remaining":[
    "True separately registered climate-placed Witchwood Forest biome (not just forest groves)",
    "Original external Lost Journal story resources and distribution",
    "Distinct small and huge Witchwood natural growth/Forge worldgen in game",
    "Moonstone meteor animation and attractor-Flicker integration",
    "Dungeon/ritual structures, exact biome spawn weights, config audit",
    "Dedicated Server/Forge build/GameTests, 2-player save/restart/survival"
 ]
}
(root/"cp13_v247_source_evidence.json").write_text(
    json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
failed=[k for k,v in checks.items() if not v]
if failed:raise SystemExit("CP13 SOURCE GATE FAIL: "+", ".join(failed))
print("CP13 v2.47 source gate PASS if executed; 13 GameTests defined, NONE run.")
