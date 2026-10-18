#!/usr/bin/env python3
"""Patch known Minecraft Forge 1.20.1 compile errors in the archived v0.7 sources.

The original binary source archive is kept unmodified on GitHub.
Changes are asserted before replacement, and applied only to the temporary build copy.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1])
java = root / "src/main/java/com/eclipse"
boss = java / "entity/EclipseBoss.java"
elite = java / "entity/EclipseElite.java"
rig = java / "client/EclipseBossKeyframeRig.java"

def replace(path: Path, original: str, replacement: str, label: str):
    contents = path.read_text(encoding="utf-8")
    if replacement in contents:
        print(f"Already fixed {label}")
        return
    count = contents.count(original)
    if count != 1:
        raise RuntimeError(f"{path}: expected exactly 1 occurrence of {label}, got {count}")
    path.write_text(contents.replace(original, replacement), encoding="utf-8")
    print(f"Fixed {label}")

replace(boss, "import net.minecraft.server.bossevents.ServerBossEvent;",
        "import net.minecraft.server.level.ServerBossEvent;", "server boss event import")
for target in (boss, elite):
    for method in ("addAdditionalSaveData", "readAdditionalSaveData"):
        replace(target,
                "@Override protected void " + method + "(CompoundTag tag)",
                "@Override public void " + method + "(CompoundTag tag)",
                f"{target.name} {method} visibility")

replace(rig,
        "private static Frame f(float t,float a,float b,float c,float d,float e,float h,float s,float p) {\n        return new Frame(t,a,b,c,d,e,h,s,p);\n    }",
        "private static Frame f(double t,double a,double b,double c,double d,double e,double h,double s,double p) {\n"
        "        return new Frame((float)t,(float)a,(float)b,(float)c,(float)d,(float)e,(float)h,(float)s,(float)p);\n"
        "    }",
        "keyframe literal float conversions")
print("Applied Forge 1.20.1 compile patches")
