#!/usr/bin/env python3
"""CP3 final historical getRecipe() position-by-position static regression.

Counts all 116 historic arrays as *mapped*. Nauseate remains intrinsically
unobtainable in Survival because the original recipe uses Blocks.END_PORTAL.
This test never confuses mapped JSON with runtime original parity.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v084_cp3_original_arrays.py arsmagica-upstream")
root=Path(sys.argv[1])
parts=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
a="arsmagicalegacy:"; m="minecraft:"
expected={
 "charm":[a+"red_rune","affinity:life","phylactery:empty"],
 "daylight":[a+"sunstone",m+"clock",a+"pure_essence_core"],
 "moonrise":[a+"moonstone",m+"clock",a+"pure_essence_core"],
 "nausea":[a+"original_end_portal_block_reagent"],
 "summon":[a+"chimerite",a+"purified_vinteum_dust",a+"cerublossom",
           a+"monster_focus","phylactery:full","etherium:DARK:1500"],
 "dismembering":[a+"base_essence_core",m+"wither_skeleton_skull",m+"bone"],
 "prosperity":[m+"gold_ingot",a+"base_essence_core",m+"gold_ingot"],
 "binding":[a+"chimerite",m+"wooden_sword",m+"stone_shovel",m+"iron_hoe",
            m+"golden_axe",m+"diamond_pickaxe","tag:binding"]
}
for key,seq in expected.items():
    data=json.loads((parts/(key+".json")).read_text(encoding="utf-8"))
    rows=data.get("recipe")
    assert isinstance(rows,list) and len(rows)==len(seq),(key,rows)
    for i,(s,mark) in enumerate(zip(rows,seq)):
        if mark.startswith("phylactery:"):
            assert s["type"]=="arsmagicalegacy:phylactery"
            assert s["full"]==(mark=="phylactery:full")
        elif mark.startswith("etherium:"):
            assert s["type"]=="arsmagicalegacy:etherium"
            assert s["types"]==["DARK"] and s["amount"]==1500
        else:
            assert s["type"]=="arsmagicalegacy:ingredient" and s["count"]==1
            ingredient=s["ingredient"]
            if mark=="affinity:life":
                assert ingredient.get("item")==a+"affinity_essence"
                assert json.loads(ingredient.get("nbt","{}")).get(
                    "arsmagicalegacy:affinity")==a+"life"
            elif mark=="tag:binding":
                assert ingredient.get("tag")==a+"original_binding_catalysts"
            else:
                assert ingredient.get("item")==mark,(key,i,ingredient,mark)
binding=json.loads((root/"src/main/generated/data/arsmagicalegacy/tags/items/original_binding_catalysts.json").read_text())
assert binding["values"]==[a+"binding_catalyst_"+x for x in
   ("sword","pickaxe","axe","shovel","hoe","bow","shield")]
itemsrc=(root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/AMItems.java").read_text()
for n in ("base_essence_core","pure_essence_core","original_end_portal_block_reagent"):
    assert 'registerItem64("'+n+'")' in itemsrc
    assert not (root/"src/main/generated/data/arsmagicalegacy/recipes"/(n+".json")).exists()
    assert (root/"src/main/resources/assets/arsmagicalegacy/models/item"/(n+".json")).exists()
    if n!="original_end_portal_block_reagent":
        assert (root/"src/main/resources/assets/arsmagicalegacy/textures/item"/(n+".png")).exists()
java=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3FinalHistoricalRecipeGameTests.java").read_text()
assert java.count('@GameTest(template="empty"')==8
report=json.loads((root/"cp3_v084_historical_final_evidence.json").read_text())
assert report["historicalClassesCovered"]==8 and report["actualItemParity"]==7
assert not report["gameplayReleaseAcceptance"]
assert "mod_version=1.5.0-restored.84" in (root/"gradle.properties").read_text()
print("PASS CP3 v0.84 8 final original ingredient arrays, 8 Forge GameTest definitions; historical uncraftable Nauseate separately recorded")
