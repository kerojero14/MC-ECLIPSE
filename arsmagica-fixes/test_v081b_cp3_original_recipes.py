#!/usr/bin/env python3
"""Static historical v0.81b ordered recipe validation."""
from pathlib import Path
import sys,json,runpy
if len(sys.argv)!=2:raise SystemExit("Usage: test_v081b_cp3_original_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
source=runpy.run_path(str(Path(__file__).with_name("v081b_cp3_original_recipes.py")),run_name="read_spec_only")
assert len(source["SPECS"])==22
for part,(_,items) in source["SPECS"].items():
    actual=json.loads((root/"src/main/generated/data/arsmagicalegacy/spell_parts"/(part+".json")).read_text())["recipe"]
    assert actual==[source["make_step"](it) for it in items],part
evidence=json.loads((root/"cp3_v081b_original_recipe_evidence.json").read_text())
assert evidence["jarSha256"]==source["SHA"]
assert len(evidence["entries"])==22
java=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch6GameTests.java").read_text()
assert java.count('@GameTest(template="empty"')==22
print("PASS v0.81b 22 original recipe arrays, 22 Forge GameTest method declarations")
