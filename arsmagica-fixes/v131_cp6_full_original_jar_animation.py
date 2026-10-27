#!/usr/bin/env python3
"""CP6 v1.31: full pixel-identical original Flicker Jar animations.

The complete PNGs from user's 1.10.2 JAR were verified byte-for-byte
against original Mithion/ArsMagica2 Git blobs:
Bottle 16x256, 16 frames, frametime=2, git sha1
8ace20f1a005d2c52f437279766ab08103bb24ce.
Captured Flicker 16x144, 9 frames, frametime=1, git sha1
df0d585e75d33a194b32c6d4bf90ac9a2347a06b.
"""
from pathlib import Path
import hashlib,base64,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v131_cp6_full_original_jar_animation.py arsmagica-upstream")
root=Path(sys.argv[1])
data=Path(__file__).resolve().parent/"assets"
base=root/"src/main/resources/assets/arsmagicalegacy"
spec=(
 ("original_flickerjar_bottle_full.b64","textures/item/flickerjar_bottle_full.png",
  "14a12491755b6e98961655435f3468e778b3dd0a94b4aeb7c3b39800d06f52e1",16,256,2),
 ("original_flickerjar_flicker_full.b64","textures/item/flickerjar_flicker_full.png",
  "8471924f79e6e1ba9f5b47558f4e094e99d340db618bee532cb70807b4e4cff7",16,144,1)
)
for name,rel,expected,width,height,frametime in spec:
    png=base64.b64decode((data/name).read_text(encoding="ascii"))
    if hashlib.sha256(png).hexdigest()!=expected or png[:8]!=b"\x89PNG\r\n\x1a\n":
        raise RuntimeError("CP6 original animated Jar atlas SHA mismatch: "+name)
    if int.from_bytes(png[16:20],"big")!=width or int.from_bytes(png[20:24],"big")!=height:
        raise RuntimeError("CP6 original animated Jar atlas dimensions mismatch: "+name)
    dest=base/rel
    if dest.exists():raise RuntimeError("CP6 refuses overwriting jar animation: "+str(dest))
    dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(png)
    dest.with_suffix(dest.suffix+".mcmeta").write_text(
        json.dumps({"animation":{"frametime":frametime}},indent=2)+"\n",
        encoding="utf-8")
for path in ("models/item/flicker_jar.json","models/item/flicker_jar_filled.json"):
    target=base/path
    obj=json.loads(target.read_text(encoding="utf-8"))
    mapping={
      "arsmagicalegacy:item/flickerjar_bottle_frame0":"arsmagicalegacy:item/flickerjar_bottle_full",
      "arsmagicalegacy:item/flickerjar_flicker_frame0":"arsmagicalegacy:item/flickerjar_flicker_full"
    }
    layers=obj.get("textures",{})
    count=0
    for key,value in layers.items():
        if value in mapping:layers[key]=mapping[value];count+=1
    if count==0:raise RuntimeError("CP6 v1.31 expected frame0 model layer: "+path)
    target.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
version=root/"gradle.properties";s=version.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.130")!=1:raise RuntimeError("v131 requires v130")
version.write_text(s.replace("mod_version=1.5.0-restored.130",
                            "mod_version=1.5.0-restored.131"),encoding="utf-8")
print("CP6 v1.31: all 16+9 ORIGINAL Jar sprite frames & mcmeta timings, byte-verified; animation Source-implemented")
