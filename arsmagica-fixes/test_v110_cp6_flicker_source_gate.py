#!/usr/bin/env python3
"""CP6 v1.10 source-only gate: original 13 operator prices, Progeny + anti-dupe.

No Gradle invocation and NO claims of passing Forge runtime tests.
The Python check verifies all 13 modes and ten historical extra-operator
power callsites rather than accepting a list of unused constants.
Original class values from user's 1.10.2-1.5.1-19 JAR.
"""
import json,re,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit(
    "Usage: test_v110_cp6_flicker_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
java=(base/"common/block/flicker/EclipseFlickerExtraOperators.java").read_text(
    encoding="utf-8")
habitat=(base/"common/block/flicker/FlickerHabitatBlockEntity.java").read_text(
    encoding="utf-8")
focus=(base/"common/item/FlickerFocusItem.java").read_text(encoding="utf-8")
expected={
 0:10,1:0,2:5,3:500,4:5,5:100,6:500,7:10,
 8:0,9:10,10:5,11:10,12:500,
}
for mode,cost in expected.items():
    assert re.search(r"case\s+"+str(mode)+r"\s*->\s*"+str(cost)+r"\s*;",java), (mode,cost)
names=["item_transport","light","interdiction","butchery","containment",
       "felled_oak","fishing","flat_lands","gentle_rains",
       "moonstone_attractor","natures_bounty","packed_earth","progeny"]
for key in names:
    assert '"'+key+'"' in focus,key
for mode in range(3,13):
    assert "case "+str(mode)+" -> " in java,(mode,"missing dispatch")
    assert "originalOperationCost("+str(mode)+")" in java,(mode,"unpaid mode")
assert "EclipseFlickerExtraOperators.tick(" in habitat
assert "cost==0 || (cost>0 && EtheriumNetwork.take(level, origin, cost)==cost)" in java
assert "if(level.getGameTime()%2000!=0)return false;" in java
assert "a.setInLove(null);" in java and "b.setInLove(null);" in java
assert "a.getClass()!=b.getClass()" in java
assert "a.getAge()==0" in java
assert "originalOperationCost(12)" in java
assert "spawnChildFromBreeding" not in java
assert "a.canMate(b)" not in java # pre-1.20 canMate requires already in love
assert java.count("originalOperationCost(11)")>=1 # real Paid PackedEarth call; rule switch uses case 11
packed=java[java.index("    private static boolean packedEarth("):
            java.index("    /** Original FlickerOperatorProgeny.DoOperation")]
for needle in (
    "BlockPos sourcePos=origin.below();",
    "if(!level.hasChunkAt(sourcePos))return false;",
    "if(!level.hasChunkAt(at))continue;",
    "Math.min(inventory.getSlots(),54)",
    "inventory.extractItem(slot,1,true)",
    "ItemStack taken=inventory.extractItem(slot,1,false);",
    "ItemStack.isSameItemSameTags(simulated,taken)",
    "restorePackedEarth(inventory,slot,taken,level,origin);",
    "if(!energy(level,origin,originalOperationCost(11)))",
    "level.setBlock(at,place,Block.UPDATE_ALL)",
):
    assert needle in packed,needle
assert packed.index("inventory.extractItem(slot,1,true)")<packed.index(
    "ItemStack taken=inventory.extractItem(slot,1,false);")<packed.index(
    "if(!energy(level,origin,originalOperationCost(11)))")<packed.index(
    "level.setBlock(at,place,Block.UPDATE_ALL)")
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6OriginalFlickerGameTests.java"
suite=tests.read_text(encoding="utf-8")
assert suite.count('@GameTest(template="empty"')==5
for case in ("thirteenOperatorsHaveOriginal1102EnergyCosts",
    "unknownOperatorCannotActOrTakePower",
    "gentleRainsOriginalZeroEtheriumMoistensFarmland",
    "packedEarthWithoutSourceCannotCreateFreeBlocks",
    "progenyNeverCreatesFreeInstantCalf"):
    assert case in suite,case
props=root/"gradle.properties"
text=props.read_text(encoding="utf-8")
if text.count("mod_version=1.5.0-restored.109")!=1:
    raise RuntimeError("CP6 final v1.10 gate expected v1.09 source installed")
props.write_text(text.replace("mod_version=1.5.0-restored.109",
                              "mod_version=1.5.0-restored.110"),encoding="utf-8")
report={
  "checkpoint":"CP6",
  "version":"1.5.0-restored.110",
  "historicalJarSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
  "operatorsRecognized":13,
  "historicalPowerPerOperation":expected,
  "extraOperatorPricingUpdated":list(range(3,13)),
  "basicHabitatModes012NotVerified":True,
  "originalProgenyInLoveMechanicInstalled":True,
  "realBlockItemPackedEarthAndRollback":True,
  "newForgeGameTestsAuthored":5,
  "forgeCompiled":False,
  "gameTestsExecuted":False,
  "dedicatedServerRestartAccepted":False,
  "cp6FullParity":False,
  "cp5FullParity":False,
  "jarBuilt":False,
  "remaining":["habitat GUI/filters/foci/nearby affinity upgrades",
    "lure and flicker entity generation; capture to real Jar",
    "mode 0-2 original 1.10.2 energy integration",
    "13 operator effect and timing parity",
    "Forge compile, all GameTests, Survival/Multiplayer"],
}
(root/"cp6_v110_source_evidence.json").write_text(json.dumps(report,indent=2)+"\n",
                                                   encoding="utf-8")
print("PASS CP6 v1.10 source: 13 historical prices, Progeny vanilla breeding, packed-earth anti-dupe, five authored Forge tests; NO run completed")
