#!/usr/bin/env python3
"""Proof against original 1.10.2 JAR bytecode-referenced recipe sequence."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v076_cp2_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
data=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
expected={
 "accelerate":["arsmagicalegacy:yellow_rune","minecraft:leather_boots","minecraft:redstone"],
 "freeze":["arsmagicalegacy:blue_rune","minecraft:snow_block"],
 "appropriation":["minecraft:ender_pearl","arsmagicalegacy:chimerite_block","minecraft:chest"],
}
for name,ingredients in expected.items():
    doc=json.loads((data/(name+".json")).read_text())
    assert [slot["ingredient"]["item"] for slot in doc["recipe"]]==ingredients,name
    assert all(slot["count"]==1 for slot in doc["recipe"]),name
m=json.loads((data/"mana_link.json").read_text())
assert m["affinities"]=={"arsmagicalegacy:lightning":0.25,"arsmagicalegacy:ender":0.25,"arsmagicalegacy:arcane":0.25}
assert "mod_version=1.5.0-restored.76" in (root/"gradle.properties").read_text()
print("PASS CP2 actual original SRG recipe mappings and ManaLink historic affinities")
