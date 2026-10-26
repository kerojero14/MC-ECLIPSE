#!/usr/bin/env python3
"""Static v0.81a recipe regression checks for the upstream overlay result."""
from pathlib import Path
import json
import sys
from importlib.machinery import SourceFileLoader
if len(sys.argv) != 2:
    raise SystemExit("Usage: test_v081a_cp3_original_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
module=SourceFileLoader("cp3_v081a",str(Path(__file__).with_name("v081a_cp3_original_recipes.py"))).load_module()
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
for name,items in module.HISTORICAL.items():
    actual=json.loads((folder/(name+".json")).read_text(encoding="utf-8"))["recipe"]
    expected=[{"type":"arsmagicalegacy:ingredient","count":1,
               "ingredient":{"item":item}} for item in items]
    assert actual==expected, (name,actual,expected)
report=json.loads((root/"cp3_v081a_original_recipe_evidence.json").read_text(encoding="utf-8"))
assert report["originalJarSha256"]==module.JAR_SHA256
assert len(report["entries"])==3
java=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch5GameTests.java").read_text(encoding="utf-8")
assert java.count('@GameTest(template="empty"')==3
print("PASS v0.81a static recipe and test source assertions: 3/3")
