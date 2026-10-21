#!/usr/bin/env python3
"""CP1 v0.66 exact serialized historical AM2 recipe sequences after patch."""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v066_cp1_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
def items(name):
    data=json.loads((folder/(name+".json")).read_text(encoding="utf-8"))
    # Mana, affinity metadata and reagents must survive the original recipe migration.
    assert "manaCost" in data and "affinities" in data and "reagents" in data
    return data["recipe"]
def ids(name):
    return [x["ingredient"].get("item","@"+x["ingredient"].get("tag",""))
            if x["type"]=="arsmagicalegacy:ingredient"
            else "ETHERIUM:"+str(x["amount"]) for x in items(name)]
expected={
"fire_damage":["arsmagicalegacy:red_rune","minecraft:flint_and_steel","@forge:dusts/vinteum"],
"frost_damage":["arsmagicalegacy:blue_rune","minecraft:snowball","@forge:gems/topaz"],
"lightning_damage":["arsmagicalegacy:yellow_rune","minecraft:iron_ingot","minecraft:stick","@forge:dusts/vinteum"],
"light":["arsmagicalegacy:white_rune","arsmagicalegacy:cerublossom","minecraft:torch","arsmagicalegacy:vinteum_torch"],
"haste":["arsmagicalegacy:yellow_rune","minecraft:redstone","minecraft:glowstone_dust"],
"touch":["@forge:dusts/vinteum","minecraft:feather","minecraft:cod","minecraft:clay_ball"],
"wall":["@forge:dusts/vinteum","arsmagicalegacy:magic_wall","minecraft:cobblestone_wall","minecraft:oak_fence","arsmagicalegacy:magic_wall","ETHERIUM:2500"]
}
for name,recipe in expected.items():
    actual=ids(name)
    assert actual==recipe,(name,actual,recipe)
    assert all(step.get("count")==1 for step in items(name) if step["type"]=="arsmagicalegacy:ingredient")
assert items("wall")[-1]["types"]==["LIGHT","NEUTRAL","DARK"]
g=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCanonicalSpellRecipesGameTests.java").read_text()
assert g.count('@GameTest(template="empty"')==7
for name in ("fireDamageOriginal","frostDamageOriginal","lightningDamageOriginal",
             "lightOriginal","hasteOriginal","touchOriginal","wallOriginal"):
    assert f'void {name}(GameTestHelper h)' in g
assert 'getSpellDataManager().getDataForPart(part)' in g
assert 'ingredient.ingredient().test(new ItemStack(item))' in g
assert 'e.amount()!=2500' in g
assert 'mod_version=1.5.0-restored.66' in (root/"gradle.properties").read_text()
print("PASS CP1 v0.66 seven ordered 1.7.10 recipes, original Wall 2500 Etherium and seven required GameTests")
