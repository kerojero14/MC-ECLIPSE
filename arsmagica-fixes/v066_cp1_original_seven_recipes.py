#!/usr/bin/env python3
"""v0.66 CP1 – seven original AM2 spell-part crafting sequences.

Source (Mithion/ArsMagica2):
  spell/components/FireDamage.java, FrostDamage.java, LightningDamage.java,
  Light.java, Haste.java; spell/shapes/Touch.java, Wall.java (getRecipeItems).
This is an ordered conversion, not a generic "similar ingredient" recipe.
Avoid adding any free resources or changing spell effects/mana multipliers.
"""
import json
from pathlib import Path
import sys

if len(sys.argv)!=2:raise SystemExit("Usage: v066_cp1_original_seven_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"

def item(name):
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":name}}
def tag(name):
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"tag":name}}
def power(amount,types=("LIGHT","NEUTRAL","DARK")):
    return {"type":"arsmagicalegacy:etherium","amount":amount,"types":list(types)}

# 1.7.10 Items.fish (raw fish meta=0) is Minecraft 1.20.1 raw cod.
# The originally metadata-encoded ore items now use equivalent Forge tags.
# The 1.7.10 generic oak fence is Minecraft 1.20.1 minecraft:oak_fence.
canonical = {
 "fire_damage":[item("arsmagicalegacy:red_rune"),
                item("minecraft:flint_and_steel"),
                tag("forge:dusts/vinteum")],
 "frost_damage":[item("arsmagicalegacy:blue_rune"),
                 item("minecraft:snowball"),
                 tag("forge:gems/topaz")],
 "lightning_damage":[item("arsmagicalegacy:yellow_rune"),
                     item("minecraft:iron_ingot"),
                     item("minecraft:stick"),
                     tag("forge:dusts/vinteum")],
 "light":[item("arsmagicalegacy:white_rune"),
          item("arsmagicalegacy:cerublossom"),
          item("minecraft:torch"),
          item("arsmagicalegacy:vinteum_torch")],
 "haste":[item("arsmagicalegacy:yellow_rune"),
          item("minecraft:redstone"),
          item("minecraft:glowstone_dust")],
 "touch":[tag("forge:dusts/vinteum"),item("minecraft:feather"),
          item("minecraft:cod"),item("minecraft:clay_ball")],
 "wall":[tag("forge:dusts/vinteum"),
         item("arsmagicalegacy:magic_wall"),
         item("minecraft:cobblestone_wall"),
         item("minecraft:oak_fence"),
         item("arsmagicalegacy:magic_wall"),
         power(2500)]
}
for name,recipe in canonical.items():
    file=folder/(name+".json")
    data=json.loads(file.read_text(encoding="utf-8"))
    original=data.get("recipe")
    if not isinstance(original,list) or len(original)<1:
        raise RuntimeError("v0.66 missing spell recipe data for "+name)
    if "affinities" not in data and "affinity_shifts" not in data:
        raise RuntimeError("v0.66 missing spell-part data markers for "+name)
    data["recipe"]=recipe
    file.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"AM2 canonical {name}: {len(original)} old steps => {len(recipe)} original steps")

props=root/"gradle.properties"
p=props.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.65")!=1:
    raise RuntimeError("v0.66 must stack on confirmed v0.65")
props.write_text(p.replace("mod_version=1.5.0-restored.65",
                           "mod_version=1.5.0-restored.66"),encoding="utf-8")
(root/"cp1_v066_original_recipe_changes.json").write_text(
    json.dumps(canonical,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print("PASS v0.66 restored 7 historical spell recipes with ingredient ordering and etherium cost")
