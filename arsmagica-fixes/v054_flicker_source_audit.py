#!/usr/bin/env python3
"""Snapshot merged v0.53 Flicker automation for the v0.54 original parity work."""
from pathlib import Path
import sys
root=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
for name in ["common/block/flicker/FlickerHabitatBlockEntity.java","common/block/flicker/EclipseFlickerExtraOperators.java","common/block/mana/EtheriumNetwork.java","common/item/FlickerFocusItem.java"]:
    p=root/name
    if not p.exists():
        print("MISSING",name);continue
    s=p.read_text(encoding="utf-8")
    print("\n=== V054 FLICKER MERGED "+name+" ===")
    if name.endswith("EtheriumNetwork.java"):
        for i,l in enumerate(s.splitlines()[:270],start=1):print(f"{i:4} {l}")
    else:
        for i,l in enumerate(s.splitlines()[:380],start=1):print(f"{i:4} {l}")
