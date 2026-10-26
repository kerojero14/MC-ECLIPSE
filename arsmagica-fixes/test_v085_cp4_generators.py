#!/usr/bin/env python3
"""CP4 generator source evidence: balances must dirty-save and capability-expire."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v085_cp4_generators.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block"
for path,tick in (
 ("blackaurem/BlackAuremBlockEntity.java","provider.add(c);"),
 ("celestialprism/CelestialPrismBlockEntity.java","provider.add(1);"),
):
    code=(base/path).read_text(encoding="utf-8")
    assert "actualSpent>0" in code,path
    assert "setChanged();" in code,path
    assert tick in code,path
    assert "void invalidateCaps()" in code and ".invalidate();" in code,path
    assert "etheriumValue" in code,path
suite=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4GeneratorPersistenceGameTests.java").read_text()
assert suite.count('@GameTest(template="empty"')==4
for keyword in ("saveWithFullMetadata()","BlackAuremBlockEntity","CelestialPrismBlockEntity","invalidateCaps()"):
    assert keyword in suite,keyword
assert "mod_version=1.5.0-restored.85" in (root/"gradle.properties").read_text()
print("PASS v0.85 four CP4 generator persistence/capability tests registered")
