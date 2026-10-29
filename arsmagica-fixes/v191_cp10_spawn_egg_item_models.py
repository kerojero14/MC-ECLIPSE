#!/usr/bin/env python3
"""CP10 v1.91 – finish 1.20.1 Forge spawn-egg model resources.
The base mod stores vanilla spawn-egg templates in src/main/generated/
assets/arsmagicalegacy/models/item, not src/main/resources. All six
new eggs require the same template to avoid missing item models.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v191_cp10_spawn_egg_item_models.py upstream")
root=Path(sys.argv[1])
models=root/"src/main/generated/assets/arsmagicalegacy/models/item"
models.mkdir(parents=True,exist_ok=True)
for id in ("hecate","darkling","earth_elemental","fire_elemental",
           "water_elemental","mana_elemental"):
    path=models/(id+"_spawn_egg.json")
    if path.exists():raise RuntimeError("CP10 spawn egg item model collision "+id)
    path.write_text(json.dumps({
        "parent":"minecraft:item/template_spawn_egg"
    },indent=2)+"\n",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.190")!=1:
    raise RuntimeError("CP10 v1.91 requires v1.90")
p.write_text(s.replace("mod_version=1.5.0-restored.190",
                       "mod_version=1.5.0-restored.191"),encoding="utf-8")
print("CP10 v1.91 six actual Forge spawn egg item models supplied (unbuilt).")
