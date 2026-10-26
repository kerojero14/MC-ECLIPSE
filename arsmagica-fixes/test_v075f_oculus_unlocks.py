#!/usr/bin/env python3
"""Validate existing skill parents and unique icon coverage."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v075f_oculus_unlocks.py arsmagica-upstream")
root=Path(sys.argv[1])/"src/main/generated"
path=root/"data/arsmagicalegacy/arsmagicalegacy/skill"
icon=root/"assets/arsmagicalegacy/textures/skill"
names=("accelerate","freeze","mana_link","mana_shield","appropriation","radius","speed","toggle")
for name in names:
    data=json.loads((path/(name+".json")).read_text())
    assert not data["hidden"] and len(data["parents"])==1
    parent=data["parents"][0].split(":",1)[1]
    assert (path/(parent+".json")).is_file(),name+" missing parent "+parent
    assert (icon/(name+".png")).read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
english=json.loads((root/"assets/arsmagicalegacy/lang/en_us.json").read_text())
german=json.loads((root/"assets/arsmagicalegacy/lang/de_de.json").read_text())
for name in names:
    key="skill.arsmagicalegacy."+name+".name"
    assert english.get(key) and german.get(key),name
print("PASS CP2 all eight Oculus skills have actual parents, icons, and translations")
