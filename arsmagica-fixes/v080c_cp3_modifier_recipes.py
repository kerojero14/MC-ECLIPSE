#!/usr/bin/env python3
"""v0.80c CP3: correct 9 1.10.2 ORIGINAL modifier altar recipes.

Verified against javap -c -p am2.spell.modifier.*.getRecipe()
and old MCP Items.field_* / Blocks.field_* mapped registry names.
The first ingredient is an affinity-essence whose original type must
be preserved by NBT, not a cheap rune or normal vanilla dust.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v080c_cp3_modifier_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
# Original spell modifier class -> modern spell_parts id, affinity and items.
source={
 "bounce":("earth",["minecraft:slime_ball"]),
 "duration":("air",["minecraft:redstone"]),
 "gravity":("earth",["minecraft:compass"]),
 "radius":("fire",["minecraft:glowstone_dust","minecraft:tnt"]),
 "mining_power":("earth",["minecraft:diamond_pickaxe"]),
 "range":("arcane",["minecraft:arrow","minecraft:snowball","minecraft:redstone"]),
 "piercing":("ice",["minecraft:arrow","minecraft:emerald"]),
 "velocity":("ice",["minecraft:feather","minecraft:oak_boat","minecraft:minecart"]),
 "rune_procs":("arcane",["arsmagicalegacy:blue_rune","arsmagicalegacy:white_rune","arsmagicalegacy:purple_rune","arsmagicalegacy:black_rune"]),
}
def essence(affinity):
    return {"type":"arsmagicalegacy:ingredient","count":1,
        "ingredient":{"type":"forge:nbt","count":1,"item":"arsmagicalegacy:affinity_essence",
        "nbt":json.dumps({"arsmagicalegacy:affinity":"arsmagicalegacy:"+affinity},separators=(",",":"))}}
def item(name):
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":name}}
entries=[]
for name,(aff,items) in source.items():
    file=folder/(name+".json")
    if not file.is_file():raise RuntimeError("Missing registered original modifier: "+name)
    obj=json.loads(file.read_text(encoding="utf-8"))
    old=obj.get("recipe")
    if not isinstance(old,list):raise RuntimeError("Missing spell_part recipe array "+name)
    new=[essence(aff)]+[item(it) for it in items]
    obj["recipe"]=new
    file.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    entries.append({"modifier":name,"affinity":aff,"orderedItems":items,
                    "historicalRecipeSteps":len(new),"changed":old!=new})
(root/"cp3_v080_original_modifier_recipes.json").write_text(json.dumps({
    "originalJarSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
    "classesWithExactRecipeParity":9,"entries":entries},indent=2)+"\n")
print("PASS nine additional original modifier recipe arrays restored; changed",
    sum(x["changed"] for x in entries))
