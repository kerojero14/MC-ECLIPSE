#!/usr/bin/env python3
"""CP4 generator and battery capability revival after chunk lifecycle."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v096_cp4_generators.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
paths={
 "obelisk/ObeliskBlockEntity.java":("etheriumProviderHolder","inventoryHolder"),
 "blackaurem/BlackAuremBlockEntity.java":("etheriumHandler",),
 "celestialprism/CelestialPrismBlockEntity.java":("etheriumHolder",)
}
for rel,fields in paths.items():
    s=(src/"common/block"/rel).read_text(encoding="utf-8")
    assert "void invalidateCaps()" in s and "void reviveCaps()" in s,rel
    for field in fields:
        assert field+".invalidate();" in s,(rel,field)
        assert field+"=LazyOptional.of(" in s,(rel,field)
        assert "final LazyOptional" not in s,(rel,field)
battery=(src/"common/block/power/EclipseManaBatteryBlockEntity.java").read_text()
assert "be instanceof EclipseManaBatteryBlockEntity)continue" not in battery
assert "tile instanceof EclipseManaBatteryBlockEntity" not in battery
assert "if(be==null||be==this)continue;" in battery
suite=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4FinalPowerLifecycleGameTests.java").read_text()
assert suite.count('@GameTest(template="empty"')==4
assert "source.getTotalStored()+dest.getTotalStored()!=4000" in suite
assert "mod_version=1.5.0-restored.96" in (root/"gradle.properties").read_text()
print("PASS CP4 v0.96 all three generator Forge LazyOptionals revive, direct battery chaining with no Etherium mint")
