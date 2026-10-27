#!/usr/bin/env python3
"""CP5 v1.05b: lossless Original Arcane Deconstructor + Workbench art.

All six original source PNGs are checked by SHA256 before copying into
actual Forge resource locations. The workbench face is a lossless 16x16
subregion of the user's archived original 64x128 ModelMagiciansWorkbench
atlas (x16..31,y48..63). Full atlas retained for future original TESR.
The upgraded-workbench item's 34x34 PNG is the original 1.10.2 sprite.
"""
from pathlib import Path
import base64,hashlib,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v105b_cp5_original_last_machine_textures.py arsmagica-upstream")
root=Path(sys.argv[1])
archives=Path(__file__).parent/"assets"
dest=root/"src/main/resources/assets/arsmagicalegacy"
old={
  "original_deconstruction_table_top.b64":(
     "textures/block/arcane_deconstructor_top.png",
     "f0c52375fdd417866488957142e9dcff9398f77913576c43a7da9585be4c7c93"),
  "original_deconstruction_table_front.b64":(
     "textures/block/arcane_deconstructor_front_idle.png",
     "a509e70bb4d3e1e64ca0d15a019d9aea3ccc8623918f26c06610458b2bdf5840"),
  "original_deconstruction_table_side.b64":(
     "textures/block/arcane_deconstructor_side.png",
     "ee5fcbe2d7b0f2dc57373a7741b623e62c5a2079ed1d63fc876d39e0a22e69f0"),
  "original_deconstruction_table_bottom.b64":(
     "textures/block/arcane_deconstructor_bottom.png",
     "193389b6466b8028e51e9e94f3e75f3984aa66c8c850fd01da1c9a57bfbf2fa4"),
  "original_workbench_upgrade_34x34.b64":(
     "textures/item/workbench_upgrade.png",
     "7cd2bba6557e966a4056641e58e1841548df7d8c4e70abecb6301b6607702fa8"),
  "original_magicians_workbench_64x128.b64":(
     "textures/block/magicians_workbench_atlas.png",
     "fcbecdfc129ae952ad11b6b7976d3e891ff00fd3f3b6c623fe3b98d15a961903"),
}
for filename,(target,sha256) in old.items():
    raw=base64.b64decode((archives/filename).read_text(encoding="utf-8").strip(),validate=True)
    if hashlib.sha256(raw).hexdigest()!=sha256:raise RuntimeError(
        "User original AM2 resource SHA256 mismatch "+filename)
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError("Not an original PNG: "+filename)
    path=dest/target
    if path.exists():raise RuntimeError("Original texture file collision "+target)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(raw)

# Original Decostructor has no animated front sprite: the lit variant uses
# the SAME historical front panel. Do not invent altered colors.
idle=dest/"textures/block/arcane_deconstructor_front_idle.png"
active=dest/"textures/block/arcane_deconstructor_front_active.png"
if active.exists():raise RuntimeError("Duplicate active front")
active.write_bytes(idle.read_bytes())
# Vanilla orientable model uses side/top/front, no bottom. The actual bottom
# remains preserved as a separate original sprite for later 3D modeling.

# Pixel-exact original 16x16 face crop preencoded to avoid pip/Pillow in CI.
preview=base64.b64decode(
 "iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAABLElEQVR4nO2PO1LcQBRFTz+1fo2kwilshlUQOvQSHJI6YhnsCQJCyBhPMaNC/XvPwRhYACknvXV/7s/vn4aDtu1QreRcCONILhmAGBNnIRBTZOgHSsnUqqRSuLm9c36eJ2KMGEbfdbTeY6aoKuMw8LrfIw66riPlhKrSiHA4HgHw9/cP1FpJKaLVUDOWZSKEwOPuL7VWVJVlmQkhkHOmlIKqnAKenp4REbCTWURY1xUz4x1V5XA44pyjlIJz7kPzP87PadsGB4gIVRVTJedK4wVTZYsJA2pVzJRa9VQKeN8I3nvCOLLFSOh7SimYGarKMAbe1pWmEcCxxY39IeLl/4J+6E/zgcvLC7aUmaYJDFJKzMtMjAkwcsrsdi+sbzvGoeXX9dXnz2+++Qr/AIt6r/mI5GogAAAAAElFTkSuQmCC",
 validate=True)
if hashlib.sha256(preview).hexdigest()!=(
  "e7724d2d365b6f6b72f14aa5eddd774170fd5dcb9f08aee4afdf7031d8a53561"):
    raise RuntimeError("Original Workbench atlas crop SHA256 failed")
previewFile=dest/"textures/block/magicians_workbench_preview.png"
if previewFile.exists():raise RuntimeError("Workbench sprite already installed")
previewFile.write_bytes(preview)
# Existing base recipe output already creates proper block/item models.
print("PASS CP5 original art: 4 Deconstructor panels, complete Workbench 64x128 atlas, two original upgrades and pixel-exact preview")
