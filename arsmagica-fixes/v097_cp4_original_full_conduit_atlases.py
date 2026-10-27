#!/usr/bin/env python3
"""CP4 v0.97: byte-exact original 64x32 Essence Conduit TESR atlases.

The two .b64 source assets in arsmagica-fixes/assets are lossless originals
from the user's ArsMagica2-1.10.2-1.5.1-19.jar, verified to have the
identical Git blob SHA-1 to base64 of the local JAR. Verify raw PNG SHA256
again here at Forge source-install time, then use entire 64x32 atlas in
the actual animated five-part BlockEntityRenderer. No fake sprite crops
or UV discontinuities on the rotating Crystal ModelPart.
"""
import base64,hashlib,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v097_cp4_original_full_conduit_atlases.py arsmagica-upstream")
root=Path(sys.argv[1])
assets=Path(__file__).parent/"assets"
destination=root/"src/main/resources/assets/arsmagicalegacy/textures/block"
destination.mkdir(parents=True,exist_ok=True)
original={
    "essence_conduit_atlas_enabled":(
        "original_essenceConduit_64x32.b64",
        "7cc75badbf2e15caa16d2fb7b22679054554d95f7c08bef78208f3161aa7add2",
    ),
    "essence_conduit_atlas_disabled":(
        "original_essenceConduitUnpowered_64x32.b64",
        "c025e981a3a19cbb115a38bcea8222dd35b4f56dca78cb1d8bf3360c901f36a8",
    ),
}
for name,(inputFile,expected) in original.items():
    path=assets/inputFile
    png=base64.b64decode(path.read_text(encoding="utf-8").strip(),validate=True)
    if hashlib.sha256(png).hexdigest()!=expected:
        raise RuntimeError("Original full-atlas SHA256 mismatch "+name)
    if not png.startswith(b"\x89PNG\r\n\x1a\n") or png[16:24]!=(
        64).to_bytes(4,"big")+(32).to_bytes(4,"big"):
        raise RuntimeError("Original Conduit atlas is not a 64x32 PNG "+name)
    output=destination/(name+".png")
    if output.exists():raise RuntimeError("Original Conduit full-atlas collision "+name)
    output.write_bytes(png)
    print("SHA256 original",name,expected)

java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/client/renderer/block/EclipseEssenceConduitBER.java"
text=java.read_text(encoding="utf-8")
for old,new in (
    ("textures/block/essence_conduit_enabled.png",
     "textures/block/essence_conduit_atlas_enabled.png"),
    ("textures/block/essence_conduit_disabled.png",
     "textures/block/essence_conduit_atlas_disabled.png"),
):
    if text.count(old)!=1:raise RuntimeError("TESR original atlas reference changed "+old)
    text=text.replace(old,new,1)
java.write_text(text,encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.96")!=1:raise RuntimeError("CP4 v0.97 requires v0.96")
props.write_text(s.replace("mod_version=1.5.0-restored.96",
                           "mod_version=1.5.0-restored.97"),encoding="utf-8")
print("PASS CP4 v0.97 byte-perfect original 1.10.2 64x32 TESR textures on modern animated five-part Conduit BER")
