#!/usr/bin/env python3
"""CP4 v0.86 static assertions before Forge gameplay tests."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v086_cp4_overflow.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
provider=(base/"common/etherium/SimpleEtheriumProvider.java").read_text()
obelisk=(base/"common/block/obelisk/ObeliskBlockEntity.java").read_text()
assert "if(value<=0)return;" in provider
assert "long result=(long)etheriumValue+(long)value;" in provider
assert "additional>=0" in provider and "(long)etheriumValue+(long)additional" in provider
assert "void invalidateCaps()" in obelisk
assert "etheriumProviderHolder.invalidate();" in obelisk
assert "inventoryHolder.invalidate();" in obelisk
assert "(long)perTick * (long)burnTime <= Integer.MAX_VALUE" in obelisk
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4ObeliskOverflowGameTests.java").read_text()
assert tests.count('@GameTest(template="empty"')==2
assert "energy.add(Integer.MAX_VALUE);" in tests
assert "energy.add(-42);" in tests
assert "node.invalidateCaps();" in tests
assert "mod_version=1.5.0-restored.86" in (root/"gradle.properties").read_text()
print("PASS CP4 v0.86 overflow/saturation and Obelisk capability expiry guards")
