#!/usr/bin/env python3
"""CP3 v0.77: historical 1.10.2 original AM2 altar recipe ordering.

Original bytecode: javap -c -p from user-provided SHA256:
0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006
for am2.spell.component.(Slowfall,Regeneration,Shield,Blink,Dig,
CreateWater,Fling,GravityWell,PlaceBlock).getRecipe().
SRG resolution is backed by the named Minecraft 1.10/1.15 mapped Items:
stone axe/pickaxe/shovel are NOT wooden, and old Dig has three iron
tools and NO rune. No ingredient-affinity shortcuts or recipe bypass.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v077_cp3_nine_original_altar_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
def item(path):return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":path}}
canonical={
    "slow_falling":["arsmagicalegacy:white_rune","minecraft:feather"],
    "regeneration":["arsmagicalegacy:blue_rune","minecraft:golden_apple"],
    "shield":["arsmagicalegacy:blue_rune","minecraft:iron_chestplate"],
    "blink":["arsmagicalegacy:purple_rune","minecraft:ender_pearl"],
    "dig":["minecraft:iron_shovel","minecraft:iron_axe","minecraft:iron_pickaxe"],
    "create_water":["arsmagicalegacy:blue_rune","minecraft:water_bucket"],
    "fling":["arsmagicalegacy:white_rune","minecraft:piston"],
    "gravity_well":["arsmagicalegacy:green_rune","minecraft:string","minecraft:stone"],
    "place_block":["minecraft:stone_axe","minecraft:stone_pickaxe","minecraft:stone_shovel","minecraft:chest"],
}
changes=[]
for name,ids in canonical.items():
    path=folder/(name+".json")
    if not path.is_file():raise RuntimeError("CP3 missing part data "+name)
    raw=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw.get("recipe"),list) or len(raw["recipe"])==0:
        raise RuntimeError("CP3 refuses to create fake spell-part "+name)
    original=raw["recipe"]
    raw["recipe"]=[item(i) for i in ids]
    path.write_text(json.dumps(raw,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    changes.append({"part":name,"original_jar_recipe":ids,
        "existing_steps":len(original),"restored_steps":len(ids),
        "changed":original!=raw["recipe"]})
manifest=root/"cp3_v077_nine_original_recipes.json"
manifest.write_text(json.dumps({"original_jar_sha256":
    "0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
    "steps":changes},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";p=props.read_text(encoding="utf-8")
old="mod_version=1.5.0-restored.76"
if p.count(old)!=1:raise RuntimeError("CP3 requires stacked v0.76")
props.write_text(p.replace(old,"mod_version=1.5.0-restored.77"),encoding="utf-8")
print("PASS CP3 nine original spell altar sequences; changed:",
    sum(x["changed"] for x in changes),"/",len(changes))
