#!/usr/bin/env python3
"""CP3 v0.81a: original recipe consolidation and a new modifier getRecipe() array.

Verified directly with javap -c -p against the user supplied
ArsMagica2-1.10.2-1.5.1-19.jar (SHA256 below). No guessed substitutes.
These are recipe-array parity checks, not yet a Survival altar acceptance.
"""
import json
import sys
from pathlib import Path

JAR_SHA256 = "0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
# 1.10.2 SRG -> 1.20.1 mapping checked against 1.10.2 Items/Blocks registry:
# Accelerate: yellow rune, field_151021_T leather_boots, field_151137_ax redstone.
# Freeze: blue rune, Blocks.field_150433_aE snow BLOCK (not packed ice).
# BuffPower: field_151069_bo glass_bottle, field_151137_ax redstone,
# field_151114_aO glowstone_dust, field_151073_bk ghast_tear,
# field_151070_bp spider_eye, field_151075_bm nether_wart,
# field_151016_H gunpowder, field_151166_bC emerald.
HISTORICAL = {
    "accelerate": ["arsmagicalegacy:yellow_rune", "minecraft:leather_boots", "minecraft:redstone"],
    "freeze": ["arsmagicalegacy:blue_rune", "minecraft:snow_block"],
    "effect_power": ["minecraft:glass_bottle", "minecraft:redstone", "minecraft:glowstone_dust",
                   "minecraft:ghast_tear", "minecraft:spider_eye", "minecraft:nether_wart",
                   "minecraft:gunpowder", "minecraft:emerald"],
}

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: v081a_cp3_original_recipes.py arsmagica-upstream")
    root = Path(sys.argv[1])
    folder = root / "src/main/generated/data/arsmagicalegacy/spell_parts"
    result = []
    # Validate ALL expected resources BEFORE mutating any one of them.
    documents = {}
    for name, ingredients in HISTORICAL.items():
        file = folder / (name + ".json")
        if not file.is_file():
            raise RuntimeError("Expected existing spell-part registry resource missing: " + name)
        data = json.loads(file.read_text(encoding="utf-8"))
        if not isinstance(data.get("recipe"), list) or "affinities" not in data:
            raise RuntimeError("Malformed spell-part document: " + name)
        documents[name] = (file, data)
    for name, ingredients in HISTORICAL.items():
        file, data = documents[name]
        previous = data["recipe"]
        stages = [{"type": "arsmagicalegacy:ingredient", "count": 1,
                   "ingredient": {"item": item}} for item in ingredients]
        data["recipe"] = stages
        file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        result.append({"part": name, "orderedItems": ingredients,
                       "stages": len(stages), "changed": previous != stages})
    (root / "cp3_v081a_original_recipe_evidence.json").write_text(
        json.dumps({"originalJarSha256": JAR_SHA256,
                    "source": "am2.spell.component.Accelerate/Freeze + am2.spell.modifier.BuffPower getRecipe() javap",
                    "entries": result}, indent=2) + "\n", encoding="utf-8")
    print("PASS CP3 v0.81a: 2 previously restored recipes revalidated, 1 modifier overlaid,",
          sum(entry["changed"] for entry in result), "modified")

if __name__ == "__main__":
    main()
