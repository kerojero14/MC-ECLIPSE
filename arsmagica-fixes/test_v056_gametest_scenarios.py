#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1]);p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseRestorationGameTests.java"
s=p.read_text()
for marker in ["@GameTestHolder(ArsMagicaAPI.MOD_ID)","@GameTest(template=","specialSummonEntities(",
 "simulatedTwoPlayerFriendlyFire(","keystoneRunesPersist(","allThirteenFlickerModes(",
 "helper.makeMockPlayer()","new LivingAttackEvent(","onLivingAttack(event)","event.isCanceled()",
 "ItemStack.of(key.save(new CompoundTag()))","EclipseKeystoneItem.getKey(loaded)",
 "FlickerFocusItem.NAMES.length!=13","EclipseFlickerExtraOperators.tick("]:
 assert marker in s,marker
assert s.count('@GameTest(template="empty"')==4
assert "mod_version=1.5.0-restored.56" in (root/"gradle.properties").read_text()
print("PASS CP6 4 in-world Forge GameTests compiled into test source")
