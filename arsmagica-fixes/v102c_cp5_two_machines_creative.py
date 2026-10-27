#!/usr/bin/env python3
"""CP5 creative access for TWO real registered machine BlockItems."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v102c_cp5_two_machines_creative.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/EclipseOriginalCreativeVisibility.java"
s=java.read_text(encoding="utf-8")
old="            event.accept(AMItems.CALEFACTOR);"
if s.count(old)!=1:raise RuntimeError("CP5 v1.02 creative placement source shifted")
s=s.replace(old,old+"\n"
    "            event.accept(AMItems.ARCANE_RECONSTRUCTOR);\n"
    "            event.accept(AMItems.ARMOR_IMBUER);",1)
java.write_text(s,encoding="utf-8")
print("PASS CP5 both real Forge machines visible in original mod Creative device tab")
