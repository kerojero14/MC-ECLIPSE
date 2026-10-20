#!/usr/bin/env python3
"""Check historically ordered original spell recipes in the merged Forge data."""
import json
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: test_v047_cp1_canonical_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
def key(step):
    if step["type"]=="arsmagicalegacy:etherium":
        return "etherium:"+str(step["amount"])+":"+"|".join(step["types"])
    ingr=step["ingredient"]
    return ingr.get("item",ingr.get("tag","")) + (
        ":"+ingr["nbt"] if "nbt" in ingr else "")
expected={
"projectile":["forge:dusts/vinteum","minecraft:arrow","minecraft:snowball"],
"rune":["arsmagicalegacy:blue_rune","arsmagicalegacy:red_rune","arsmagicalegacy:white_rune",
        "arsmagicalegacy:black_rune","arsmagicalegacy:orange_rune","arsmagicalegacy:purple_rune",
        "arsmagicalegacy:yellow_rune"],
"channel":["arsmagicalegacy:arcane_ash",
           'arsmagicalegacy:affinity_essence:{"arsmagicalegacy:affinity":"arsmagicalegacy:arcane"}',
           "arsmagicalegacy:tarma_root","etherium:500:LIGHT|NEUTRAL|DARK"],
"zone":["arsmagicalegacy:tarma_root","forge:gems/moonstone","forge:gems/sunstone","minecraft:diamond"],
"heal":["arsmagicalegacy:green_rune","arsmagicalegacy:aum"],
"blink":["arsmagicalegacy:purple_rune","minecraft:ender_pearl"],
"dig":["arsmagicalegacy:orange_rune","minecraft:iron_shovel","minecraft:iron_pickaxe"],
"transplace":["arsmagicalegacy:red_rune","minecraft:compass","arsmagicalegacy:blue_rune",
              "minecraft:ender_pearl"]
}
for name,ordering in expected.items():
    data=json.loads((folder/(name+".json")).read_text(encoding="utf-8"))
    recipe=data["recipe"]
    actual=[key(r) for r in recipe]
    assert actual==ordering,(name,actual,ordering)
    for r in recipe:
        assert r["type"] in ("arsmagicalegacy:ingredient","arsmagicalegacy:etherium")
        if r["type"]=="arsmagicalegacy:ingredient":
            assert r["count"]==1,(name,r)
assert "mod_version=1.5.0-restored.47" in (root/"gradle.properties").read_text(encoding="utf-8")
report=json.loads((root/"cp1_original_recipe_changes.json").read_text(encoding="utf-8"))
assert len(report)==8
print("PASS CP1: eight AM2 canonical recipes retain original item order, variants and etherium")
