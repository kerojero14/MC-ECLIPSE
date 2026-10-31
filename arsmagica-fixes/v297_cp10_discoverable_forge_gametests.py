#!/usr/bin/env python3
"""Paket 3 v2.97: register all 18 existing CP10 Forge GameTests.

CP10 v1.90, v1.97 and v2.01 created these tests under src/test/java,
which is not on the normal Forge runGameTestServer runtime classpath.
As CP12 v2.39 already did for its 41 tests, MOVE (not copy) these
three CP10 test classes to main/java so Forge can discover them.
Source staging only; execution remains part of CP15.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
 raise SystemExit("Usage: v297_cp10_discoverable_forge_gametests.py upstream")
root=Path(sys.argv[1])
base="com/github/minecraftschurlimods/arsmagicalegacy/test"
old=root/"src/test/java"/base
new=root/"src/main/java"/base
new.mkdir(parents=True,exist_ok=True)
classes={
 "EclipseCP10CreatureGameTests.java":6,
 "EclipseCP10CompletionGameTests.java":7,
 "EclipseCP10MageGameTests.java":5,
}
for name,n in classes.items():
 p=old/name;dst=new/name
 if not p.is_file() or dst.exists():raise RuntimeError("Cannot move unique CP10 GameTest "+name)
 body=p.read_text(encoding="utf-8")
 if body.count("@GameTest(")!=n or '@GameTestHolder("arsmagicalegacy")' not in body:
  raise RuntimeError("CP10 test count/holder drift "+name)
 p.rename(dst)
if sum(classes.values())!=18:raise RuntimeError("CP10 GameTest count drift")
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.296")!=1:
 raise RuntimeError("CP10 v2.97 requires v2.96")
props.write_text(v.replace("mod_version=1.5.0-restored.296",
                            "mod_version=1.5.0-restored.297",1),encoding="utf-8")
print("CP10 v2.97: exactly 18 GameTests discoverable in Forge main source; 0 executed")
