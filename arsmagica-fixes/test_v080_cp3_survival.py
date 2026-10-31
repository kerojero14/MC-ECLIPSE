#!/usr/bin/env python3
"""CP3 safety source regression. This is NOT a substitute for Forge GameTests."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v080_cp3_survival.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
src=(base/"common/etherium/SimpleEtheriumProvider.java").read_text()
for s in ("if(amount <= 0 || etheriumValue <= 0) return 0;",
          "int spent = Math.min(etheriumValue, amount);",
          "etheriumValue -= spent;",
          "callback.onConsume(level, consumerPos, spent);"):
    assert s in src,s
obelisk=(base/"common/block/obelisk/ObeliskBlockEntity.java").read_text()
assert ".setCallback((level, consumerPos, actualSpent) -> {" in obelisk
assert "if(actualSpent > 0 && level != null && !level.isClientSide())" in obelisk
assert "setChanged();" in obelisk
ingredient=(base/"common/spell/EtheriumSpellIngredient.java").read_text()
assert "if(amount() <= 0) return this;" in ingredient
assert "int spent=iEtheriumProvider.consume(level,pos,amount);" in ingredient
assert "if(spent < 0 || spent > amount)" in ingredient
assert "if(amount == 0) return null;" in ingredient
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3EtheriumSurvivalGameTests.java").read_text()
assert tests.count('@GameTest(template="empty"')==5
for key in ("negativeEtheriumDoesNotMintPower","donorNeverOverspendsAcrossExhaustion",
            "realAltarConsumesPartialAndExhaustsObelisk","obeliskManaPersistsAfterServerReload",
            "partiallyCompletedAltarQueueSurvivesReload"):
    assert key in tests
assert "mod_version=1.5.0-restored.80" in (root/"gradle.properties").read_text()
print("PASS v0.80 CP3 exact energy debits and five installed Survival GameTests")
