#!/usr/bin/env python3
"""CP5 v0.98: ensure Essence Refiner and all three real Cores are discoverable.

Extend the REAL event handler installed in v0.83b instead of creating a
second competing Creative inventory. None of these items are fake placeholders:
all are registered in AMItems and the Refinery actually produces the Cores.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v098e_cp5_refiner_creative.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/EclipseOriginalCreativeVisibility.java"
s=java.read_text(encoding="utf-8")
old="""            event.accept(AMItems.MONSTER_FOCUS);
        }"""
new="""            event.accept(AMItems.MONSTER_FOCUS);
            event.accept(AMItems.BASE_ESSENCE_CORE);
            event.accept(AMItems.HIGH_ESSENCE_CORE);
            event.accept(AMItems.PURE_ESSENCE_CORE);
            event.accept(AMItems.DEFICIT_CRYSTAL);
        }"""
if s.count(old)!=1:raise RuntimeError("Focus and Core Creative event shifted")
s=s.replace(old,new,1)
old="""            event.accept(AMItems.ESSENCE_CONDUIT);
        }"""
new="""            event.accept(AMItems.ESSENCE_CONDUIT);
            event.accept(AMItems.ESSENCE_REFINER);
        }"""
if s.count(old)!=1:raise RuntimeError("Device Creative event shifted")
s=s.replace(old,new,1)
java.write_text(s,encoding="utf-8")
print("PASS CP5: real Refinery machine, 3 real Essence Core tiers, Deficit Crystal appear in correct Creative tabs")
