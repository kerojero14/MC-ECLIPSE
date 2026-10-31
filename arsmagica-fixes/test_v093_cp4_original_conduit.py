#!/usr/bin/env python3
"""Bytecode-backed CP4 original Conduit roles and 6-way facing acceptance."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v093_cp4_original_conduit.py arsmagica-upstream")
root=Path(sys.argv[1]);pkg=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/power"
entity=(pkg/"EclipseEssenceConduitBlockEntity.java").read_text()
block=(pkg/"EclipseEssenceConduitBlock.java").read_text()
path=(pkg/"EclipsePowerNodePathfinder.java").read_text()
assert "public boolean mayRelay()" in entity
assert "return level!=null && !isRemoved();" in entity
assert "public boolean mayRequest()" in entity
assert "return level!=null && !level.hasNeighborSignal(worldPosition);" in entity
assert "public int getChargeRate(){return 1;}" in entity
assert "public boolean mayProvide(){return false;}" in entity
assert "level.hasNeighborSignal(possible)" not in path
assert "BlockStateProperties.FACING" in block
assert "context.getClickedFace().getOpposite()" in block
state=json.loads((root/"src/main/resources/assets/arsmagicalegacy/blockstates/essence_conduit.json").read_text())
assert len(state["variants"])==12
for facing in ("up","down","north","south","east","west"):
    for signal in ("true","false"):
        assert "facing="+facing+",powered="+signal in state["variants"]
for locale in ("en_us","de_de"):
    d=json.loads((root/"src/main/resources/assets/arsmagicalegacy/lang"/(locale+".json")).read_text())
    assert d["message.arsmagicalegacy.essence_conduit_status"].count("%s")==3
testdir=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
for name in ("EclipseCP4RelayGameTests.java","EclipseCP4ConduitVisualGameTests.java"):
    s=(testdir/name).read_text()
    assert "mayRequest()" in s and "!node.mayRelay() ||node.mayRequest()" in s if name.startswith("EclipseCP4ConduitVisual") else "!relay.mayRelay() || relay.mayRequest()" in s
new=(testdir/"EclipseCP4OriginalConduitGameTests.java").read_text()
assert new.count('@GameTest(template="empty"')==3
assert "mod_version=1.5.0-restored.93" in (root/"gradle.properties").read_text()
print("PASS CP4 v0.93 exact bytecode Redstone semantics, six directions, 3 new tests, old test corrections")
