#!/usr/bin/env python3
"""CP5 v1.05c: real final two Forge Creative items and version bump.

Install after all Deconstructor/Workbench source, icons and GameTests.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v105c_cp5_last_two_creative.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/EclipseOriginalCreativeVisibility.java"
s=file.read_text(encoding="utf-8")
anchor="            event.accept(AMItems.ARMOR_IMBUER);"
if s.count(anchor)!=1:raise RuntimeError("CP5 Creative events must follow v1.02 source")
s=s.replace(anchor,anchor+"\n"
  "            event.accept(AMItems.ARCANE_DECONSTRUCTOR);\n"
  "            event.accept(AMItems.MAGICIANS_WORKBENCH);\n"
  "            event.accept(AMItems.WORKBENCH_CRAFT_UPGRADE);\n"
  "            event.accept(AMItems.WORKBENCH_STORAGE_UPGRADE);",1)
file.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
content=props.read_text(encoding="utf-8")
if content.count("mod_version=1.5.0-restored.104")!=1:
    raise RuntimeError("CP5 v1.05 must follow Workbench v1.04")
props.write_text(content.replace("mod_version=1.5.0-restored.104",
                                 "mod_version=1.5.0-restored.105"),encoding="utf-8")
print("PASS CP5 v1.05 last two registered machines and both real Workbench Upgrades visible in Creative, version 1.5.0-restored.105")
