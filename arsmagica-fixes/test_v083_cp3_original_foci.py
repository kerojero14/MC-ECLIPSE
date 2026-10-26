#!/usr/bin/env python3
"""Statically verify original five Focus crafting grids, seven altar sequences
and texture existence; Forge GameTests verify runtime data independently."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v083_cp3_original_foci.py arsmagica-upstream")
root=Path(sys.argv[1])
data=root/"src/main/generated/data/arsmagicalegacy"
focus={
 "lesser_focus":([" G ","GRG"," G "],{"G":"minecraft:gold_nugget","R":"minecraft:glass"}),
 "standard_focus":([" R ","RFR"," R "],{"R":"minecraft:redstone","F":"arsmagicalegacy:lesser_focus"}),
 "greater_focus":(["A A","PFP","A A"],{"A":"arsmagicalegacy:arcane_ash","P":"arsmagicalegacy:chimerite","F":"arsmagicalegacy:standard_focus"}),
 "mana_focus":(["P","F","P"],{"P":"arsmagicalegacy:vinteum_dust","F":"arsmagicalegacy:standard_focus"}),
 "monster_focus":(["S","F","S"],{"S":"minecraft:iron_sword","F":"arsmagicalegacy:standard_focus"})
}
for name,(pattern,key) in focus.items():
    file=data/"recipes"/(name+".json")
    raw=json.loads(file.read_text(encoding="utf-8"))
    assert raw["type"]=="minecraft:crafting_shaped",name
    assert raw["pattern"]==pattern,name
    assert raw["key"]=={k:{"item":v} for k,v in key.items()},name
    assert raw["result"]["item"]=="arsmagicalegacy:"+name
    assets=root/"src/main/resources/assets/arsmagicalegacy"
    assert (assets/"models/item"/(name+".json")).is_file()
    assert (assets/"textures/item"/(name+".png")).is_file()
    png=(assets/"textures/item"/(name+".png")).read_bytes()
    assert png[:8]==b"\x89PNG\r\n\x1a\n",name
parts={
 "falling_star":5,"mana_blast":3,"mana_link":4,"mana_shield":3,
 "beam":6,"self":4,"toggle":3
}
for name,length in parts.items():
    dataobj=json.loads((data/"spell_parts"/(name+".json")).read_text(encoding="utf-8"))
    assert isinstance(dataobj["recipe"],list) and len(dataobj["recipe"])==length,name
    assert all(stage["count"]==1 if stage["type"]=="arsmagicalegacy:ingredient" else stage["amount"]==500 for stage in dataobj["recipe"]),name
for n in ["mana_link","mana_shield","mana_blast"]:
    sequence=json.loads((data/"spell_parts"/(n+".json")).read_text())["recipe"]
    assert any(stage.get("ingredient",{}).get("item")=="arsmagicalegacy:mana_focus" for stage in sequence),n
report=json.loads((root/"cp3_v083_focus_recipe_evidence.json").read_text())
assert len(report["historicalFocusGrids"])==5 and len(report["originalSpellParts"])==7
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalFocusRecipesGameTests.java").read_text()
assert tests.count('@GameTest(template="empty"')==7
assert "mod_version=1.5.0-restored.83" in (root/"gradle.properties").read_text()
creative=(root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/EclipseOriginalCreativeVisibility.java").read_text()
assert creative.count("event.accept(AMItems.")==7
assert "CreativeModeTabs.INGREDIENTS" in creative and "CreativeModeTabs.FUNCTIONAL_BLOCKS" in creative

print("PASS CP3 v0.83 five historical Focus grids + pixels, seven real spell-part recipe sequences + seven registered GameTests")
