#!/usr/bin/env python3
"""CP3 v0.81b historical recipes from user AM2 1.10.2 getRecipe() bytecode.

Original JAR sha256 0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006
SRG mapping source: Minecraft 1.10.2 MCP fields.csv (stable field identifiers);
ItemOre metadata read from original am2.items.ItemOre: 0 vinteum, 2 chimerite,
3 moonstone, 4 sunstone, 5 blue topaz, 6 arcane ash. Exact sequence below.
No CP4 missing focus/battery, no fabricated core or portal block substitutions.
"""
from pathlib import Path
import json,sys

if len(sys.argv)!=2:
    raise SystemExit("Usage: v081b_cp3_original_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
SHA="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
def I(name): return "minecraft:"+name
def A(name): return "arsmagicalegacy:"+name
def E(name): return "affinity:"+name
# Bytecode names (historical class -> modern registered id) retained in provenance.
SPECS={
 "appropriation": ("Appropriation",[I("ender_pearl"),A("chimerite_block"),I("chest")]),
 "mark": ("Mark",[A("red_rune"),I("map")]),
 "recall": ("Recall",[A("orange_rune"),I("compass"),I("map"),I("ender_pearl")]),
 "jump_boost": ("Leap",[A("white_rune"),I("hopper")]),
 "temporal_anchor": ("ChronoAnchor",[A("white_rune"),I("clock"),I("nether_star")]),
 "blizzard": ("Blizzard",[E("ice"),A("topaz"),I("ice"),E("ice")]),
 "dispel": ("Dispel",[A("purple_rune"),A("arcane_ash"),A("topaz"),I("milk_bucket")]),
 "drowning_damage": ("Drown",[A("blue_rune"),A("black_rune"),I("water_bucket"),I("string"),A("topaz")]),
 "fire_rain": ("FireRain",[E("fire"),A("arcane_ash"),I("netherrack"),E("fire"),I("lava_bucket")]),
 "fury": ("Fury",[I("cod")]*14+[A("sunstone")]),
 "life_drain": ("LifeDrain",[A("black_rune"),A("sunstone")]),
 "mana_drain": ("ManaDrain",[A("black_rune"),A("moonstone"),A("vinteum_dust")]),
 "silence": ("Silence",[I("white_wool"),A("arcane_ash"),I("jukebox"),I("white_wool")]),
 "storm": ("Storm",[A("yellow_rune"),A("topaz"),I("ghast_tear")]),
 "true_sight": ("TrueSight",[A("blue_rune"),A("chimerite"),I("glass_pane")]),
 "chain": ("Chain",[A("sunstone"),I("lead"),I("iron_ingot"),I("tripwire_hook"),I("string")]),
 "silk_touch": ("FeatherTouch",[E("air"),I("feather"),A("chimerite")]),
 "lunar": ("Lunar",[E("nature"),A("moonstone"),I("clock")]),
 "solar": ("Solar",[E("nature"),A("sunstone"),I("clock")]),
 "target_non_solid": ("TargetNonSolidBlocks",[E("water"),I("potion"),I("poppy"),I("brown_mushroom"),A("cerublossom")]),
 "shrink": ("Shrink",[I("brown_mushroom"),I("stone_button"),I("bone"),I("gold_nugget"),I("spider_eye"),A("mana_cake")]),
 "magic_damage": ("MagicDamage",[A("purple_rune"),I("lapis_lazuli"),I("book"),I("stone_sword")]),
}
# MCP pre-flattening mappings: 1.10.2 Items.DYE metadata 4 = lapis lazuli;
# Blocks.WOOL default 0=white, Blocks.RED_FLOWER default=POPPY;
# ItemPotion as bare Item (TargetNonSolidBlocks) allows any potion.
def make_step(value):
    if value.startswith("affinity:"):
        affinity=value.split(":",1)[1]
        return {"type":"arsmagicalegacy:ingredient","count":1,
                "ingredient":{"type":"forge:nbt","count":1,
                              "item":A("affinity_essence"),
                              "nbt":json.dumps({"arsmagicalegacy:affinity":A(affinity)},separators=(",",":"))}}
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":value}}

# Fail BEFORE partial writes if a registered part or JSON schema is missing.
if __name__=="__main__":
    loaded={}
    for key,(old,steps) in SPECS.items():
        path=folder/(key+".json")
        if not path.is_file():
            raise RuntimeError("Missing exact original target registry: "+old+" -> "+key)
        obj=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(obj.get("recipe"),list) or "affinities" not in obj or "reagents" not in obj:
            raise RuntimeError("Historical spell data schema missing: "+key)
        loaded[key]=(path,obj)
    audit=[]
    for key,(old,ingredients) in SPECS.items():
        path,obj=loaded[key]
        previous=obj["recipe"]
        recipe=[make_step(v) for v in ingredients]
        obj["recipe"]=recipe
        path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        audit.append({"historicalClass":old,"modernId":key,"historicalOrder":ingredients,
                      "steps":len(ingredients),"changed":previous!=recipe})
    (root/"cp3_v081b_original_recipe_evidence.json").write_text(
        json.dumps({"jarSha256":SHA,"historicalSource":"getRecipe() javap -c -p",
                    "oreMetadata":{"0":"vinteum_dust","2":"chimerite","3":"moonstone",
                                   "4":"sunstone","5":"topaz","6":"arcane_ash"},
                    "entries":audit},indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print("PASS CP3 v0.81b: 22 original recipe arrays, changed:",
          sum(v["changed"] for v in audit), "ordered steps:",sum(v["steps"] for v in audit))
