#!/usr/bin/env python3
"""Read actual CP2 restored Java, without confusing upstream code with v0.36 overlay.
Only prints targeted class excerpts to Github Actions logs; does not mutate code.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v048_cp2_audit.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
files=[
"common/spell/shape/Binding.java",
"common/spell/EclipseOriginalBinding.java",
"common/spell/EclipseOriginalBindingManager.java",
"common/item/BoundItem.java",
"common/item/BoundTools.java",
"common/handler/BoundToolHandler.java",
"common/item/EclipseBoundBowPower.java",
"common/item/BoundToolEvents.java",
"common/spell/EclipseBindingSpellIngredient.java",
"common/block/altar/EclipseAltarConsumables.java",
"common/item/BindingCatalystItem.java",
"common/block/altar/AltarCoreBlockEntity.java",
"common/init/AMItems.java",
"common/spell/Spell.java",
]
for f in files:
    p=src/f
    if not p.exists():
        print("CP2 MISSING",f)
        continue
    s=p.read_text(encoding="utf-8")
    lines=s.splitlines()
    print("\n===== CP2 actual merged "+f+" lines "+str(len(lines))+" =====")
    if f.endswith("AltarCoreBlockEntity.java"):
        interesting=[i for i,l in enumerate(lines) if any(k in l for k in (
            "binding","Binding","eclipseBindingType","finishRecipe","capture","isCrafting"))]
        selected=set()
        for i in interesting:
            selected.update(range(max(i-7,0),min(i+13,len(lines))))
        for i in sorted(selected):
            print(f"{i+1:4} {lines[i]}")
    elif f.endswith("AMItems.java"):
        for i,l in enumerate(lines):
            if any(k in l.lower() for k in ("bound","binding","catalyst","bow","axe","shovel","hoe","pickaxe","sword")):
                print(f"{i+1:4} {l}")
    elif f.endswith("Spell.java"):
        for i,l in enumerate(lines):
            if any(k in l for k in ("Binding", "makeSpell", "validate()", "modifier")) and i>340:
                print(f"{i+1:4} {l}")
    else:
        for i,l in enumerate(lines[:350]):
            print(f"{i+1:4} {l}")
