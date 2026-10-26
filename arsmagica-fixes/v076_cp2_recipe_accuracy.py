#!/usr/bin/env python3
"""v0.76 CP2: correct 1.10.2 SRG recipe constants using original JAR bytecode.

MCP/SRG cross-reference:
 - Accelerate: field_151021_T leather_boots, field_151137_ax redstone
 - Freeze: Blocks.field_150433_aE snow BLOCK (not packed ice)
 - Appropriation: Items.field_151079_bi ender_pearl
These were incorrect/unknown in v0.75, making CP2 recipes non-original.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v076_cp2_recipe_accuracy.py arsmagica-upstream")
root=Path(sys.argv[1])
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
def unit(item):return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":item}}
truth={
 "accelerate":["arsmagicalegacy:yellow_rune","minecraft:leather_boots","minecraft:redstone"],
 "freeze":["arsmagicalegacy:blue_rune","minecraft:snow_block"],
 "appropriation":["minecraft:ender_pearl","arsmagicalegacy:chimerite_block","minecraft:chest"],
}
for name,items in truth.items():
    path=folder/(name+".json")
    obj=json.loads(path.read_text(encoding="utf-8"))
    if name=="appropriation":
        expected=[{"tag":"arsmagicalegacy:original_appropriation_first_item"},
                  {"item":"arsmagicalegacy:chimerite_block"},{"item":"minecraft:chest"}]
        if [x["ingredient"] for x in obj["recipe"]]!=expected:
            raise RuntimeError("Appropriation recipe was changed before v0.76")
    elif len(obj["recipe"]) != len(items):
        raise RuntimeError(name+" expected "+str(len(items))+" original slots")
    obj["recipe"]=[unit(s) for s in items]
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
# The original ManaLink supplies not just one single-affinity shift; its source
# declares LIGHTNING/ENDER/ARCANE and getAffinityShift=0.25 each.
mana=folder/"mana_link.json"
spec=json.loads(mana.read_text(encoding="utf-8"))
if spec.get("affinities") not in ({}, {"arsmagicalegacy:lightning":0.25,
                                   "arsmagicalegacy:ender":0.25,
                                   "arsmagicalegacy:arcane":0.25}):
    raise RuntimeError("v0.76 ManaLink affinity source drift")
spec["affinities"]={"arsmagicalegacy:lightning":0.25,
                    "arsmagicalegacy:ender":0.25,
                    "arsmagicalegacy:arcane":0.25}
mana.write_text(json.dumps(spec,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
assert s.count("mod_version=1.5.0-restored.75")==1
props.write_text(s.replace("mod_version=1.5.0-restored.75","mod_version=1.5.0-restored.76"),encoding="utf-8")
print("PASS v0.76 three exact original altar recipes and 3-affinity ManaLink data")
