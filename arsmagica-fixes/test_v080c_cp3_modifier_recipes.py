#!/usr/bin/env python3
"""Prove nine historic modifier recipes are present with typed affinities."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v080c_cp3_modifier_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);manifest=json.loads((root/"cp3_v080_original_modifier_recipes.json").read_text())
assert manifest["classesWithExactRecipeParity"]==9
assert manifest["originalJarSha256"]=="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
for entry in manifest["entries"]:
    obj=json.loads((folder/(entry["modifier"]+".json")).read_text())
    items=obj["recipe"]
    assert len(items)==entry["historicalRecipeSteps"]
    first=items[0]["ingredient"]
    assert first["item"]=="arsmagicalegacy:affinity_essence"
    assert json.loads(first["nbt"])=={"arsmagicalegacy:affinity":"arsmagicalegacy:"+entry["affinity"]}
    assert [step["ingredient"]["item"] for step in items[1:]]==entry["orderedItems"]
test=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalModifiersGameTests.java").read_text()
assert test.count('@GameTest(template="empty"')==9
print("PASS nine original modifiers, affinities, ingredient orders and runtime tests")
