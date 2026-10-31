#!/usr/bin/env python3
"""CP4 v0.94 source verification of original five-piece animated Conduit."""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v094_cp4_conduit_3d.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
ber=(src/"client/renderer/block/EclipseEssenceConduitBER.java").read_text()
client=(src/"client/ClientInit.java").read_text()
block=(src/"common/block/power/EclipseEssenceConduitBlock.java").read_text()
for marker in (
    "BlockEntityRenderer<EclipseEssenceConduitBlockEntity>",
    "LayerDefinition.create(definition,64,32).bakeRoot()",
    'addOrReplaceChild("base"', 'addOrReplaceChild("pedestal"',
    'addOrReplaceChild("crystal"', 'addOrReplaceChild("border3"',
    'addOrReplaceChild("border4"', "crystal.xRot=", "crystal.yRot=",
    "crystal.zRot=", "RenderType.entityCutout(",
    "root.render(stack,consumer,combinedLight,combinedOverlay);"):
    assert marker in ber,marker
assert "registerBlockEntityRenderer(AMBlockEntities.ESSENCE_CONDUIT.get(), EclipseEssenceConduitBER::new);" in client
assert "return RenderShape.INVISIBLE;" in block
models=root/"src/main/resources/assets/arsmagicalegacy/models/block"
for flavor in ("enabled","disabled"):
    data=json.loads((models/("essence_conduit_"+flavor+".json")).read_text())
    assert len(data["elements"])==5
    assert data["elements"][0]["to"]==[14,2,14]
    assert data["elements"][1]["to"]==[12,7,12]
    assert data["elements"][2]["to"]==[10,12,10]
item=json.loads((models/"essence_conduit.json").read_text())
assert item["parent"]=="arsmagicalegacy:block/essence_conduit_enabled"
assert "mod_version=1.5.0-restored.94" in (root/"gradle.properties").read_text()
print("PASS CP4 v0.94 original five-piece animated Conduit renderer and item shape")
