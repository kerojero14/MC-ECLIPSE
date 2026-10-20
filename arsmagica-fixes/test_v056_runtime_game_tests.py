#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1]);p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/RestoredMechanicsGameTests.java"
s=p.read_text()
for name in ["survivalKeystoneThreeRunes","multiplayerDifferentKeysRejectCrossAccess",
             "keystoneFrameAndWorldNbtPersistence","registeredSpecialMobsHaveOriginalCombatStats",
             "summonLimitAcrossLoadedWorld","allThirteenFlickerModesPersist"]:
 assert "public static void "+name+"(GameTestHelper test)" in s,name
assert s.count('@GameTest(template="empty"')==6
assert "test.fail(" in s and "test.succeed();" in s
assert "EclipseOriginalSummonManager.summon(" in s
assert "frameReady()" in s and "saveWithFullMetadata()" in s
assert "mod_version=1.5.0-restored.56" in (root/"gradle.properties").read_text()
print("PASS six real Forge GameTest methods created in test source set")
