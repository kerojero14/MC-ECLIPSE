#!/usr/bin/env python3
"""Verify all nine historical recipes were loaded as real JSON data."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v077_cp3_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);data=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
canonical={
    "slow_falling":["arsmagicalegacy:white_rune","minecraft:feather"],
    "regeneration":["arsmagicalegacy:blue_rune","minecraft:golden_apple"],
    "shield":["arsmagicalegacy:blue_rune","minecraft:iron_chestplate"],
    "blink":["arsmagicalegacy:purple_rune","minecraft:ender_pearl"],
    "dig":["minecraft:iron_shovel","minecraft:iron_axe","minecraft:iron_pickaxe"],
    "create_water":["arsmagicalegacy:blue_rune","minecraft:water_bucket"],
    "fling":["arsmagicalegacy:white_rune","minecraft:piston"],
    "gravity_well":["arsmagicalegacy:green_rune","minecraft:string","minecraft:stone"],
    "place_block":["minecraft:stone_axe","minecraft:stone_pickaxe","minecraft:stone_shovel","minecraft:chest"],
}
for name,steps in canonical.items():
    obj=json.loads((data/(name+".json")).read_text(encoding="utf-8"))
    assert [x.get("ingredient",{}).get("item") for x in obj["recipe"]]==steps,name
    assert len(obj["recipe"])==len(steps),name
    assert all(x["type"]=="arsmagicalegacy:ingredient" and x["count"]==1 for x in obj["recipe"]),name
    assert isinstance(obj["affinities"],dict),name
report=json.loads((root/"cp3_v077_nine_original_recipes.json").read_text())
assert report["original_jar_sha256"]=="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
assert len(report["steps"])==9
assert "mod_version=1.5.0-restored.77" in (root/"gradle.properties").read_text()
print("PASS nine historical CP3 recipes, exact steps and original SHA")
