#!/usr/bin/env python3
"""Static v0.79 exact sequence + 13 generated server GameTests evidence."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v079_cp3_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);j=json.loads((root/"cp3_v079_original_recipes.json").read_text())
assert j["originalJarSha256"]=="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
assert len(j["entries"])==13
data=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
for part in j["entries"]:
    doc=json.loads((data/(part["part"]+".json")).read_text())
    seq=doc["recipe"]
    assert seq and [x["ingredient"]["item"] for x in seq]==part["items"],part["part"]
    assert all(x["type"]=="arsmagicalegacy:ingredient" and x["count"]==1 for x in seq),part["part"]
    assert isinstance(doc["affinities"],dict)
t=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3RecipeBatch3GameTests.java").read_text()
assert t.count('@GameTest(template="empty"')==13
assert "mod_version=1.5.0-restored.79" in (root/"gradle.properties").read_text()
print("PASS v0.79 13 original JAR recipe arrays, registry data and in-world GameTest declarations")
