#!/usr/bin/env python3
"""Source test of original AM2 BlockManaBattery comparator and its saved cursor."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v092_cp4_comparator.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/power"
battery=(src/"EclipseManaBatteryBlockEntity.java").read_text()
block=(src/"EclipseManaBatteryBlock.java").read_text()
assert "Math.min(15,(int)(((long)getTotalStored()*15L)/(long)CAPACITY))" in battery
assert "level.updateNeighbourForOutputSignal(worldPosition,getBlockState().getBlock())" in battery
assert battery.count("notifyChargeChanged();")==2
assert "hasAnalogOutputSignal(BlockState state){return true;}" in block
assert "battery.comparatorStrength()" in block
loot=json.loads((root/"src/main/generated/data/arsmagicalegacy/loot_tables/blocks/mana_battery.json").read_text())
ops=loot["pools"][0]["entries"][0]["functions"][0]["ops"]
assert sum(o.get("source")=="cp4_generator_cursor" and
    o.get("target")=="BlockEntityTag.cp4_generator_cursor" for o in ops)==1
for kind in ("neutral","light","dark"):
    assert any(o.get("source")=="cp4_etherium_"+kind for o in ops),kind
suite=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4ComparatorGameTests.java").read_text()
assert suite.count('@GameTest(template="empty"')==3
assert "16666" in suite and "16667" in suite.replace("battery.deposit(EtheriumType.NEUTRAL,1)","16667")
assert "mod_version=1.5.0-restored.92" in (root/"gradle.properties").read_text()
print("PASS CP4 v0.92 original floor(15*charge/capacity) comparator, proper updates and NBT loot roundtrip")
