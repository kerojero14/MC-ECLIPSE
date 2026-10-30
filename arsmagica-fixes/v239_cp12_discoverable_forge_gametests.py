#!/usr/bin/env python3
"""CP12 v2.39 – expose the 41 preexisting CP12 GameTest Java classes to
Forge's RUNNABLE main/gameTest classpath.

Gradle src/test/java contains unit tests but is not present in the
normal mod JAR / Forge runGameTestServer launch classpath. We MOVE the
9 independent CP12 GameTestHolder classes to src/main/java, keeping
the original package, preserving registration and avoiding duplicate
compileTestJava classes. This makes tests DISCOVERABLE, not PASSED.

Forge GameTestServer must still actually run before closing CP12.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v239_cp12_discoverable_forge_gametests.py upstream")
root=Path(sys.argv[1])
fromdir=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
todir=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
todir.mkdir(parents=True,exist_ok=True)
classes={
 "EclipseCP12TransportGameTests.java":8,
 "EclipseCP12NegativeGameTests.java":3,
 "EclipseCP12EverstoneGameTests.java":5,
 "EclipseCP12CrystalMarkerGameTests.java":4,
 "EclipseCP12MarkerTransportGameTests.java":5,
 "EclipseCP12MarkerBatchGameTests.java":3,
 "EclipseCP12MarkerGhostMenuGameTests.java":4,
 "EclipseCP12SpellExportGameTests.java":4,
 "EclipseCP12FinalNetworkRecipeGameTests.java":5
}
total=0
for name,count in classes.items():
 src=fromdir/name
 dest=todir/name
 if not src.exists() or dest.exists():
     raise RuntimeError("Cannot stage unique CP12 GameTest class "+name)
 code=src.read_text(encoding="utf-8")
 if code.count("@GameTest(")!=count or '@GameTestHolder("arsmagicalegacy")' not in code:
     raise RuntimeError("CP12 GameTest class count or holder drift: "+name)
 src.rename(dest)
 total+=count
if total!=41:raise RuntimeError("CP12 expected exactly 41 test methods")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.238")!=1:
 raise RuntimeError("v2.39 follows v2.38")
props.write_text(s.replace("mod_version=1.5.0-restored.238",
                           "mod_version=1.5.0-restored.239"),encoding="utf-8")
print("CP12 v2.39: "+str(total)+" real GameTest methods now visible in Forge main classes; ZERO tests executed by this source patch")
