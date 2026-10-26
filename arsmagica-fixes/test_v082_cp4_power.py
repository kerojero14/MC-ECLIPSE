#!/usr/bin/env python3
"""CP4 v0.82 source/asset integration assertions, not an in-game simulation."""
from pathlib import Path
import json,sys,hashlib
if len(sys.argv)!=2:raise SystemExit("Usage: test_v082_cp4_power.py arsmagica-upstream")
root=Path(sys.argv[1])
pkg=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/power"
classes=["EclipseManaBatteryBlock","EclipseManaBatteryBlockEntity",
         "EclipseEssenceConduitBlock","EclipseEssenceConduitBlockEntity",
         "EclipsePowerNodeRegistry","EclipsePowerNodePathfinder"]
for name in classes:
    f=pkg/(name+".java")
    assert f.is_file(),f
    assert "arsmagicalegacy" in f.read_text(),f
java=(pkg/"EclipseManaBatteryBlockEntity.java").read_text()
assert "CAPACITY=250000,CHARGE_RATE=1000,REQUEST_INTERVAL=20" in java
assert "tag.putLongArray(LINKS," in java and "BlockPos.of(packed)" in java
assert "getEtheriumProviderCapability()" in java and "getEtheriumConsumerCapability()" in java
assert "level.hasNeighborSignal(pos)" in java and "world!=getLevel()" in java
assert "getTotalStored()>0 && getStored(type)==0" in java
path=(pkg/"EclipsePowerNodePathfinder.java").read_text()
assert "RADIUS=10" in path and "MAX_HOPS=8" in path
assert "level.hasChunkAt(candidate)" in path and "level.hasNeighborSignal(position)" in path
for name in ("mana_battery","essence_conduit"):
    for ext in ("blockstates","models/block","models/item"):
        path=root/"src/main/resources/assets/arsmagicalegacy"/ext/(name+".json")
        assert path.is_file(),path
        json.loads(path.read_text())
    for parent in ("recipes","loot_tables/blocks"):
        path=root/"src/main/generated/data/arsmagicalegacy"/parent/(name+".json")
        assert path.is_file(),path
        json.loads(path.read_text())
# Original AMRecipes bytecode: IVI/VAV/IVI and " C"/" S"/"SSS".
# Forge 1.20.1 requires equal 3-column shaped JSON row lengths.
battery=json.loads((root/"src/main/generated/data/arsmagicalegacy/recipes/mana_battery.json").read_text())
conduit=json.loads((root/"src/main/generated/data/arsmagicalegacy/recipes/essence_conduit.json").read_text())
assert battery["pattern"]==["IVI","VAV","IVI"]
assert battery["key"]=={"I":{"item":"arsmagicalegacy:chimerite"},
                        "V":{"item":"arsmagicalegacy:vinteum_dust"},
                        "A":{"item":"arsmagicalegacy:arcane_ash"}}
assert conduit["pattern"]==[" C "," S ","SSS"]
assert conduit["key"]=={"S":{"item":"minecraft:stone"},"C":{"item":"arsmagicalegacy:chimerite"}}
texture=root/"src/main/resources/assets/arsmagicalegacy/textures/block"
for name,sha in (
 ("mana_battery","b9e09681080bb392616a2d04e5a6e0728fd16bfd5277ef8a65f289e7fc1ec80b"),
 ("essence_conduit","18f4e70c05f5624f3c0e39f24ba501e6ee71eaed3dbc97ca3e0e536a19613c9d")):
    file=texture/(name+".png")
    assert file.is_file() and hashlib.sha256(file.read_bytes()).hexdigest()==sha,name
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4PowerNetworkGameTests.java").read_text()
assert tests.count('@GameTest(template="empty"')==4
assert "testBatterySaveLoadRestoresBothTypesAndLinks" in tests
assert "testWrenchLinkTransfersExactGeneratorCharge" in tests
props=(root/"gradle.properties").read_text()
assert "mod_version=1.5.0-restored.82" in props
print("PASS CP4: six Java classes, two registered power blocks, two BE capabilities, original textures, crafting, four Forge GameTests")
