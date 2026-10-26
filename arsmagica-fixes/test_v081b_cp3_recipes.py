#!/usr/bin/env python3
"""Original code-equivalent 16 recipe sequences including old power-pair contraction."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v081b_cp3_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);manifest=json.loads((root/"cp3_v081b_original_sixteen_recipes.json").read_text())
assert manifest["count"]==16 and manifest["cp4Cp8DependenciesExplicitlyGated"]
for item in manifest["parts"]:
    name=item["part"]
    path=root/"src/main/generated/data/arsmagicalegacy/spell_parts"/(name+".json")
    original=json.loads(path.read_text())
    assert original["recipe"]==item["ingredients"],name
    assert len(original["recipe"])==item["modernStages"]
    assert len(original["recipe"])+sum(x["type"]=="arsmagicalegacy:etherium" for x in original["recipe"])==item["originalArraySize"]
g=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch6GameTests.java").read_text()
assert g.count('@GameTest(template="empty"')==16
assert 'if(power.amount()!=amount' in g
print("PASS CP3 16 original recipes with actual historical Etherium source-array semantics")
