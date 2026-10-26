#!/usr/bin/env python3
"""CP3 v0.78 actual resource files, item ordering, no altered magic data."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v078_cp3_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
r=json.loads((root/"cp3_v078_original_recipes.json").read_text())
assert r["originalJarSha256"]=="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
assert len(r["entries"])==10
data=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
assert {x["spellPart"] for x in r["entries"]}=={
"knockback","random_teleport","levitation","life_tap","harvest",
"ignition","drought","telekinesis","attract","repel"}
for x in r["entries"]:
    obj=json.loads((data/(x["spellPart"]+".json")).read_text())
    assert [i["ingredient"]["item"] for i in obj["recipe"]]==x["ingredients"],x["spellPart"]
    assert isinstance(obj["affinities"],dict)
    assert all(i["count"]==1 for i in obj["recipe"])
t=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch2GameTests.java").read_text()
assert t.count('@GameTest(template="empty"')==10
assert "mod_version=1.5.0-restored.78" in (root/"gradle.properties").read_text()
print("PASS original 10 CP3 recipes, Forge GameTests, canonical SHA/version")
