#!/usr/bin/env python3
"""Expose genuine Calefactor and Charge Focus in existing Forge Creative tabs."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v099d_cp5_calefactor_creative.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/EclipseOriginalCreativeVisibility.java"
s=path.read_text(encoding="utf-8")
for original,new in (
    ("            event.accept(AMItems.MANA_FOCUS);",
     "            event.accept(AMItems.MANA_FOCUS);\n            event.accept(AMItems.CHARGE_FOCUS);"),
    ("            event.accept(AMItems.ESSENCE_REFINER);",
     "            event.accept(AMItems.ESSENCE_REFINER);\n            event.accept(AMItems.CALEFACTOR);"),
):
    if s.count(original)!=1:raise RuntimeError("CP5 Creative tab anchor drift "+original)
    s=s.replace(original,new,1)
path.write_text(s,encoding="utf-8")
print("PASS CP5 Charge Focus and real Calefactor block discoverable in existing Forge creative tabs")
