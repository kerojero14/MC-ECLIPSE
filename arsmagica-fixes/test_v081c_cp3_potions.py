#!/usr/bin/env python3
import json,runpy,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v081c_cp3_potions.py arsmagica-upstream")
root=Path(sys.argv[1]);module=runpy.run_path(str(Path(__file__).with_name("v081c_cp3_potion_recipes.py")),run_name="only_specs")
assert len(module["SPECS"])==7
for key,(_,items) in module["SPECS"].items():
  obj=json.loads((root/"src/main/generated/data/arsmagicalegacy/spell_parts"/(key+".json")).read_text())
  assert obj["recipe"]==[module["step"](v) for v in items],key
tag=json.loads((root/"src/main/generated/data/arsmagicalegacy/tags/items/original_dyes.json").read_text())
assert tag["values"]==["minecraft:"+s for s in module["ORIGINAL_DYES"]]
j=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalPotionsGameTests.java").read_text()
assert j.count('@GameTest(template="empty"')==7
print("PASS v0.81c seven authentic typed-potion/dye recipes and Forge GameTest declarations")
