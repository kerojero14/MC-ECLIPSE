#!/usr/bin/env python3
"""Check no free forge recipe for original specialty components."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v075e_recipe_gates.py arsmagica-upstream")
root=Path(sys.argv[1])/"src/main/generated/data/arsmagicalegacy"
part=root/"spell_parts"
expected={"mana_link":4,"mana_shield":3,"appropriation":3,"radius":3,"speed":4,"toggle":3}
for name,count in expected.items():
    obj=json.loads((part/(name+".json")).read_text())
    assert len(obj["recipe"])==count,name
    assert all(v["type"]=="arsmagicalegacy:ingredient" for v in obj["recipe"])
    assert all("item" in v["ingredient"] or "tag" in v["ingredient"] for v in obj["recipe"])
assert json.loads((part/"mana_link.json").read_text())["recipe"][2]["ingredient"]["item"]=="arsmagicalegacy:crystal_wrench"
for name in ("mage","battlemage"):
    obj=json.loads((root/("tags/items/"+name+"_armor.json")).read_text())
    assert len(obj["values"])==4
print("PASS six CP2 recipe gates prevent start/end-only crafting; historical missing ingredients remain explicit")
