#!/usr/bin/env python3
"""CP4 v0.91 static test: both exact user-JAR texture crops and real redstone state."""
import json,hashlib,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v091_cp4_conduit_visual.py arsmagica-upstream")
root=Path(sys.argv[1])
assets=root/"src/main/resources/assets/arsmagicalegacy"
original={
"essence_conduit_enabled":"644bae33cb0485c8b3f543c2977ddc7b6d419fa4c92c0362d393624df4c960d9",
"essence_conduit_disabled":"ca24958e3b7ff1bfe5e511d53d6095d336bc44b2217105a005772649936da57b",
}
for name,sha in original.items():
    png=(assets/"textures/block"/(name+".png")).read_bytes()
    assert png.startswith(b"\x89PNG\r\n\x1a\n"),name
    assert hashlib.sha256(png).hexdigest()==sha,name
    model=json.loads((assets/"models/block"/(name+".json")).read_text())
    assert model["textures"]["all"]=="arsmagicalegacy:block/"+name
state=json.loads((assets/"blockstates/essence_conduit.json").read_text())
assert state["variants"]["powered=false"]["model"]=="arsmagicalegacy:block/essence_conduit_enabled"
assert state["variants"]["powered=true"]["model"]=="arsmagicalegacy:block/essence_conduit_disabled"
java=(root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/power/EclipseEssenceConduitBlock.java").read_text()
for marker in ("BlockStateProperties.POWERED","registerDefaultState(",
               "createBlockStateDefinition(","getStateForPlacement(",
               "neighborChanged(","onPlace(","syncPowered(",
               "level.hasNeighborSignal(pos)"):
    assert marker in java,marker
suite=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4ConduitVisualGameTests.java").read_text()
assert suite.count('@GameTest(template="empty"')==2
assert "mod_version=1.5.0-restored.91" in (root/"gradle.properties").read_text()
print("PASS CP4 v0.91 exact original redstone Conduit atlas pixels, 2 visual states, update logic, two Forge tests")
