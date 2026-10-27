#!/usr/bin/env python3
"""CP5 two-machine art – exact historical sprites where verifiable.

Armor Imbuer 1.10.2 original top and bottom (16x16) are byte-identical;
the side is currently a preview using the actual top texture until the
animated historical 7,269-byte side atlas is ported. The original
Reconstructor 32x32 main atlas is SHA256 verified. Its full OBJ/ring
renderer is a later CP5 original-visual polish task.
Do not claim that these are complete final historical renderers.
"""
import base64,hashlib,sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v102b_cp5_original_machine_art.py arsmagica-upstream")
root=Path(sys.argv[1])
source=Path(__file__).parent/"assets"
dest=root/"src/main/resources/assets/arsmagicalegacy"
entries={
  "original_armor_imbuer_top.b64":("textures/block/armor_imbuer_top.png",
     "4b074fd264f0048ee70386154149767899264de983bc0a5230beaa0d7374c422"),
  "original_armor_imbuer_bottom.b64":("textures/block/armor_imbuer_bottom.png",
     "f3c07c61c8500802a58891d9f104d89dd4ee2a98356bef5eace162e29b55d362"),
  "original_arcane_reconstructor_atlas.b64":("textures/block/arcane_reconstructor_original.png",
     "0a9e183540b001f1f5d32ad0427f1d0541d220a30920b31887258c2c1f30244e"),
}
for input,(name,sha) in entries.items():
    encoded=(source/input).read_text().strip()
    b=base64.b64decode(encoded,validate=True)
    if hashlib.sha256(b).hexdigest()!=sha:raise RuntimeError("AM2 original item atlas SHA256 mismatch "+input)
    p=dest/name
    if p.exists():raise RuntimeError("CP5 texture duplicate "+name)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(b)

armor=dest/"models/block/armor_imbuer.json"
powered=dest/"models/block/armor_imbuer_active.json"
for file in (armor,powered):
    model=json.loads(file.read_text())
    if model["parent"]!="minecraft:block/cube_all":
        raise RuntimeError("Unexpected Armor 3D preview model "+str(file))
    file.write_text(json.dumps({"parent":"minecraft:block/cube_bottom_top",
       "textures":{"top":"arsmagicalegacy:block/armor_imbuer_top",
           "bottom":"arsmagicalegacy:block/armor_imbuer_bottom",
           "side":"arsmagicalegacy:block/armor_imbuer_top"}},indent=2)+"\n")
for f in ("arcane_reconstructor","arcane_reconstructor_active"):
    p=dest/"models/block"/(f+".json")
    model=json.loads(p.read_text())
    if model.get("parent")!="minecraft:block/orientable":
        raise RuntimeError("Original Reconstructor baked preview source changed")
    model["textures"]={
      "top":"arsmagicalegacy:block/arcane_reconstructor_original",
      "side":"arsmagicalegacy:block/arcane_reconstructor_original",
      "front":"arsmagicalegacy:block/arcane_reconstructor_original",
    }
    p.write_text(json.dumps(model,indent=2)+"\n")
print("PASS CP5: 2 Armor original full sprite PNGs + Reconstructor original 32x32 atlas with SHA256, registered texture models")
