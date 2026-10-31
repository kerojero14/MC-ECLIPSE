#!/usr/bin/env python3
"""CP14 optional exact-original 1.10.2 GUI/OGG resource-pack builder.

This is NOT a new patch-chain version and does not modify the 1.20.1
mod source. It creates a portable Minecraft 1.20.1 resource pack so
the user's original GUIs/three selected original sounds can be loaded
at CLIENT runtime even when CI builds the CP14 fallback visuals
without access to the user's original, locally attached .jar.

Usage:
  python3 arsmagica-fixes/build_cp14_original_resourcepack.py \
      /path/to/ArsMagica2-1.10.2-1.5.1-19.jar \
      /path/to/MC_Eclipse_ArsMagica_CP14_Original_Assets.zip

This pack requires the mod's CP14 SoundEvent IDs from v2.64. It does
not install/compile ArsMagica by itself or claim full 110 OGG parity.
"""
import sys,zipfile,hashlib,json
from pathlib import Path
if len(sys.argv)!=3:raise SystemExit("Usage: build_cp14_original_resourcepack.py originalAM2.jar output.zip")
jar=Path(sys.argv[1]);dest=Path(sys.argv[2])
if not jar.is_file():raise SystemExit("Missing original AM2 jar: "+str(jar))
expected="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
actual=hashlib.sha256(jar.read_bytes()).hexdigest()
if actual!=expected:
 raise SystemExit("Wrong original AM2 JAR: expected "+expected+" got "+actual)

gui={
 "astral_barrier":"astralBarrierGui",
 "magicians_workbench":"magicians_workbench",
 "calefactor":"calefactorGui",
 "arcane_deconstructor":"deconstruction_table_GUI",
 "armor_imbuer":"ArmorUpgradeGUI",
 "essence_refiner":"essenceExtractorGui_2",
 # Already included in the current patched mod – packaged also for
 # resource-pack owners who want to override a custom client texture pack.
 "crystal_marker":"crystalMarker",
 "flicker_habitat":"FlickerHabitat",
 "seer_stone":"seerStoneGui",
}
sounds={
 "block.astral_barrier.activate":"misc/gateway/open",
 "block.astral_barrier.reject":"spell/rune/cast",
 "block.everstone.reconstruct":"misc/reconstructor/complete",
}
lang={
 "subtitle.arsmagicalegacy.block.astral_barrier.activate":"Astral Barrier awakens",
 "subtitle.arsmagicalegacy.block.astral_barrier.reject":"Astral Barrier blocks teleportation",
 "subtitle.arsmagicalegacy.block.everstone.reconstruct":"Everstone reforms"
}
metadata={"format":15,"target":"Minecraft 1.20.1 / MC Eclipse Ars Magica CP14 v2.64+",
          "originOriginalJarSha256":expected,"assets":{}}
soundmap={}
dest.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(jar) as source,zipfile.ZipFile(dest,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as pack:
 def write(name,data):
  pack.writestr(name,data)
  metadata["assets"][name]=hashlib.sha256(data).hexdigest()
 for target,origin in gui.items():
  raw=source.read("assets/arsmagica2/textures/gui/"+origin+".png")
  if not raw.startswith(b"\x89PNG\r\n\x1a\n"):raise RuntimeError("Original GUI invalid PNG "+origin)
  write("assets/arsmagicalegacy/textures/gui/"+(
      "cp14_"+target if target in {
        "magicians_workbench","calefactor","arcane_deconstructor",
        "armor_imbuer","essence_refiner"
      } else target)+".png",raw)
 for event,sourceName in sounds.items():
  raw=source.read("assets/arsmagica2/sounds/"+sourceName+".ogg")
  if not raw.startswith(b"OggS"):raise RuntimeError("Original OGG invalid "+sourceName)
  filename="cp14/"+event.replace(".","_")
  write("assets/arsmagicalegacy/sounds/"+filename+".ogg",raw)
  soundmap[event]={
   "replace":True,
   "sounds":[{"name":"arsmagicalegacy:"+filename,"stream":False}],
   "subtitle":"subtitle.arsmagicalegacy."+event
  }
 # Resource pack patches ONLY the 3 defined events, not the whole mod
 # sound bank; replace:true avoids mixing modern fallback and original.
 write("assets/arsmagicalegacy/sounds.json",
       (json.dumps(soundmap,indent=2)+"\n").encode())
 write("assets/arsmagicalegacy/lang/en_us.json",
       (json.dumps(lang,indent=2)+"\n").encode())
 write("pack.mcmeta",(json.dumps({
  "pack":{"pack_format":15,
          "description":"MC Eclipse Ars Magica – CP14 user-original GUI & sound overlay"}},
     ensure_ascii=False,indent=2)+"\n").encode())
 readme=("MC ECLIPSE / ARS MAGICA CP14 – ORIGINAL VISUAL/AUDIO OVERLAY\n\n"
  "Source: user's own ArsMagica2-1.10.2-1.5.1-19.jar,\n"
  "SHA256 "+expected+"\n\n"
  "Install this ZIP UNEXTRACTED in Minecraft 1.20.1 resourcepacks,\n"
  "enable it ABOVE any other Ars Magica resource pack.\n"
  "It changes only GUI textures and three CP14 SoundEvents; it is not a mod.\n"
  "Use with the matching CP14 v2.64+ restored Ars Magica Forge JAR.\n"
  "Actual menu/inventory layouts are defined by the mod and are unaffected.\n"
  "Full 1:1 geometry and all 110 original sounds are NOT claimed.\n")
 write("README_CP14.txt",readme.encode())
 pack.writestr("CP14_SHA256_MANIFEST.json",
   json.dumps(metadata,ensure_ascii=False,indent=2)+"\n")
print("Created exact-original CP14 client resource pack:",dest)
print("Source SHA256:",expected,"GUI count",len(gui),"original sound count",len(sounds))
