#!/usr/bin/env python3
"""CP3 v0.80b: nine more original 1.10.2 recipes, no fabricated ingredients.

Direct 1.10.2 class bytecode getRecipe() plus Items/Blocks mappings from
MCP 1.10.2 (checked field_151061_bv=end_eye, field_151073_bk=ghast_tear,
field_151104_aV=bed, field_150343_Z=obsidian, field_151055_y=stick).

Nauseate uses the old unattainable end_portal BLOCK. It stays explicitly
unobtainable rather than creating a fake craftable item recipe.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v080b_cp3_more_original_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);dir=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
original={
 "slowness":["arsmagicalegacy:green_rune","minecraft:slime_ball"],
 "astral_distortion":["arsmagicalegacy:purple_rune","minecraft:ender_eye"],
 "rift":["arsmagicalegacy:white_rune","arsmagicalegacy:purple_rune","minecraft:chest","minecraft:ender_eye"],
 "watery_grave":["arsmagicalegacy:blue_rune","minecraft:stone","minecraft:leather_boots"],
 "flight":["arsmagicalegacy:white_rune","minecraft:nether_star","minecraft:ghast_tear"],
 "wizards_autumn":["minecraft:oak_sapling","arsmagicalegacy:green_rune","minecraft:stick","minecraft:iron_ingot"],
 "divine_intervention":["arsmagicalegacy:purple_rune","minecraft:red_bed","minecraft:ender_pearl"],
 "ender_intervention":["arsmagicalegacy:purple_rune","minecraft:obsidian","minecraft:obsidian","minecraft:flint_and_steel","minecraft:ender_pearl"],
 "grow":["arsmagicalegacy:green_rune","minecraft:bone_meal"],
}
res=[]
for name,items in original.items():
    path=dir/(name+".json")
    if not path.is_file():raise RuntimeError("Expected original 1.20.1 id missing "+name)
    doc=json.loads(path.read_text(encoding="utf-8"))
    before=doc.get("recipe")
    if not isinstance(before,list) or "affinities" not in doc:raise RuntimeError("Source parity error "+name)
    steps=[{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":item}} for item in items]
    doc["recipe"]=steps
    path.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    res.append({"part":name,"originalSteps":len(items),"ingredients":items,
                "oldSteps":len(before),"changed":before!=steps})
nausea_path=dir/"nausea.json"
nauseate=json.loads(nausea_path.read_text(encoding="utf-8"))
# Historical AM2 1.10.2 Nauseate getRecipe() requires an end_portal block.
# There is no Survival-obtainable end_portal Item on Forge 1.20.1; do
# NOT silently accept a non-original item from an earlier overlay.
nauseate["recipe"]=[]
nausea_path.write_text(json.dumps(nauseate,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
out=root/"cp3_v080_more_original_recipes.json"
out.write_text(json.dumps({"historicalJarSha256":
  "0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
  "entries":res,"historicalNotSurvivalCraftable":{"Nauseate":"Blocks.field_150384_bq = minecraft:end_portal is not obtainable as a survival item"}},
  ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("PASS nine additional historical recipes, impossible portal item NOT substituted; changed=",sum(x["changed"] for x in res))
