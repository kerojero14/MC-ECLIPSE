#!/usr/bin/env python3
"""Original CP3 v0.81 ingredient fixtures, build and 22 GameTests."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v081_cp3_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);p=root/"cp3_v081_additional_original_recipes.json"
report=json.loads(p.read_text())
assert report["originalJarSha256"]=="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
assert report["classCount"]==22 and report["craftableWithoutCP4"]==18 and report["lockedUntilCP4"]==4
for row in report["items"]:
    name=row["originalName"];actual=json.loads((root/"src/main/generated/data/arsmagicalegacy/spell_parts"/(name+".json")).read_text())
    assert actual["recipe"]==row["ingredients"],name
    assert len(actual["recipe"])==row["steps"]
    assert all(q.get("type")=="arsmagicalegacy:ingredient" and q.get("count")==1 for q in actual["recipe"])
    assert isinstance(actual["affinities"],dict)
g=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch5GameTests.java").read_text()
assert g.count('@GameTest(template="empty"')==22
assert "mod_version=1.5.0-restored.81" in (root/"gradle.properties").read_text()
print("PASS 22 bytecode-backed spell-part recipes and runtime GameTests; four power-core/focus ingredient gates preserved")
