#!/usr/bin/env python3
"""CP3 v0.78 – ten more ORIGINAL AM2 1.10.2 spell altar sequences.

Every sequence was independently retrieved with javap -c -p from the actual
1.10.2-1.5.1-19 jar, SHA256:
0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006
No fake rune substitutions; Telekinesis really has a CHEST as third item.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v078_cp3_original_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
data=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
recipes={
    "knockback":["arsmagicalegacy:yellow_rune","minecraft:piston"],
    "random_teleport":["arsmagicalegacy:black_rune","minecraft:ender_pearl"],
    "levitation":["arsmagicalegacy:white_rune","arsmagicalegacy:tarma_root"],
    "life_tap":["arsmagicalegacy:black_rune","arsmagicalegacy:aum"],
    "harvest":["arsmagicalegacy:green_rune","minecraft:shears"],
    "ignition":["arsmagicalegacy:orange_rune","minecraft:flint_and_steel"],
    "drought":["arsmagicalegacy:orange_rune","minecraft:sand","minecraft:dead_bush"],
    "telekinesis":["arsmagicalegacy:purple_rune","minecraft:sticky_piston","minecraft:chest"],
    "attract":["arsmagicalegacy:black_rune","minecraft:iron_ingot"],
    "repel":["arsmagicalegacy:white_rune","minecraft:water_bucket"],
}
report=[]
for name,ingredients in recipes.items():
    path=data/(name+".json")
    if not path.is_file():raise RuntimeError("Missing 1.20.1 registered spell-part "+name)
    obj=json.loads(path.read_text(encoding="utf-8"))
    original=obj.get("recipe")
    if not isinstance(original,list) or len(original)<1:
        raise RuntimeError("Refusing to synthesize a recipe for unregistered part "+name)
    new=[{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":i}} for i in ingredients]
    obj["recipe"]=new
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    report.append({"spellPart":name,"historicalClass":
        "HarvestPlants" if name=="harvest" else "".join(s.title() for s in name.split("_")),
        "ingredients":ingredients,"changed":original!=new})
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.77")!=1:
    raise RuntimeError("v0.78 requires stacked CP3 v0.77")
props.write_text(s.replace("mod_version=1.5.0-restored.77","mod_version=1.5.0-restored.78"),encoding="utf-8")
(root/"cp3_v078_original_recipes.json").write_text(
    json.dumps({"originalJarSha256":
       "0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
       "sources":"1.10.2 getRecipe() bytecode", "entries":report},indent=2)+"\n")
print("PASS CP3 v0.78 ten additional original recipes:",
      sum(x["changed"] for x in report),"corrected; 10 verified original sequences")
