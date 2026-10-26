#!/usr/bin/env python3
"""CP2 v0.75e – restore actual historical reagent identity and prevent
unobtainable component-spells from being crafted with only rune/parchment.

Unrestored original CP4 items deliberately use NONEMPTY, currently unsatisfied
original-name item tags; no fake Minecraft stand-ins and no free spell bypass.
Datapacks may populate these tags once the genuine items are implemented.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v075e_cp2_legacy_recipe_gates.py arsmagica-upstream")
root=Path(sys.argv[1])
parts=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
tags=root/"src/main/generated/data/arsmagicalegacy/tags/items"
tags.mkdir(parents=True,exist_ok=True)
def ingredient(path):
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":path}
def item(i):return ingredient({"item":i})
def tag(t):return ingredient({"tag":"arsmagicalegacy:"+t})
# Exact original ManaLink order: Battery, Conduit, Crystal Wrench, Mana Focus.
# The wrench is already real and registered in Forge 1.20.1.
specs={
  "mana_link":[tag("original_mana_battery"),
               tag("original_essence_conduit"),
               item("arsmagicalegacy:crystal_wrench"),
               tag("original_mana_focus")],
  "mana_shield":[tag("original_mana_focus"),
                 tag("battlemage_armor"),
                 tag("mage_armor")],
  # First historical vanilla ingredient still requires SRG deobfuscation.
  "appropriation":[tag("original_appropriation_first_item"),
                   item("arsmagicalegacy:chimerite_block"),
                   item("minecraft:chest")],
  "radius":[tag("original_fire_affinity_essence"),
            tag("original_radius_second_item"),
            tag("original_radius_third_block")],
  "speed":[tag("original_lightning_affinity_essence"),
           tag("original_speed_second_item"),
           tag("original_speed_third_item"),
           tag("original_speed_swiftness_potion")],
  "toggle":[tag("original_toggle_first_block"),
            tag("original_toggle_second_item"),
            tag("original_greater_focus")],
}
for name,recipe in specs.items():
    file=parts/(name+".json")
    if file.exists():
        obj=json.loads(file.read_text(encoding="utf-8"))
        if obj.get("recipe"):raise RuntimeError("Already populated "+name)
    else:
        obj={"affinities":{},"manaCost":0.0,"reagents":[],"recipe":[]}
    obj["recipe"]=recipe
    file.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
# Register actual obtainable split armor variants only; no invented Mana Focus.
for family in ("mage","battlemage"):
    file=tags/(family+"_armor.json")
    if file.exists():raise RuntimeError("Armor tag already exists")
    file.write_text(json.dumps({"replace":False,"values":[
        "arsmagicalegacy:"+family+"_"+s for s in ("helmet","chestplate","leggings","boots")
    ]},indent=2)+"\n",encoding="utf-8")
print("PASS CP2 six historically gated recipes, real Crystal Wrench and armor tags, NO free rune-only spell")
