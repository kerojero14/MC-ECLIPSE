#!/usr/bin/env python3
"""CP14 standalone, no-build, verified original-resource-pack exporter.
Includes ALL 110 old 1.10.2 OGG sound files, nine original GUI PNGs,
four original Mana/Burnout HUD atlas PNGs; maps sound events where
modern Forge 1.20.1 ArsMagicaLegacy names remain semantically equivalent.
Extra old samples are stored safely in the pack but DO NOT get newly
invented registered SoundEvents or gameplay triggers.

Usage:
 python3 arsmagica-fixes/build_cp14_complete_110_soundpack.py \
  /path/to/ArsMagica2-1.10.2-1.5.1-19.jar \
  /path/to/MC_Eclipse_CP14_Original_GUIs_HUD_110_Sounds.zip

Validates original JAR SHA256, OGG/PNG signatures and output ZIP CRC.
Requires the matching restored CP14 Forge JAR for added SoundEvents.
"""
import zipfile,hashlib,json,sys
from pathlib import Path
if len(sys.argv)!=3:raise SystemExit(__doc__)
jar=Path(sys.argv[1]);out=Path(sys.argv[2])
sha="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
if not jar.is_file() or hashlib.sha256(jar.read_bytes()).hexdigest()!=sha:
 raise SystemExit("Verified user's ORIGINAL AM2 1.10.2 JAR required, SHA-256 "+sha)
gui={
 "astral_barrier":"astralBarrierGui",
 "cp14_magicians_workbench":"magicians_workbench",
 "cp14_calefactor":"calefactorGui",
 "cp14_arcane_deconstructor":"deconstruction_table_GUI",
 "cp14_armor_imbuer":"ArmorUpgradeGUI",
 "cp14_essence_refiner":"essenceExtractorGui_2",
 "crystal_marker":"crystalMarker",
 "flicker_habitat":"FlickerHabitat",
 "seer_stone":"seerStoneGui"}
hud={"cp14_mana_bar":"Mana_Bar",
     "cp14_mana_level":"Mana_Level",
     "cp14_fatigue_bar":"Fatigue_Bar",
     "cp14_fatigue_level":"Fatigue_Level"}
mapped={
 **{"spell.cast."+x:"spell.cast."+x for x in
     ("air","arcane","earth","ender","fire","ice","life","lightning",
      "nature","none","water")},
 **{"spell.loop."+x:"spell.loop."+x for x in
     ("air","arcane","earth","ender","fire","ice","life","lightning",
      "nature","water")},
 "spell.contingency":"spell.contingency.cast",
 "spell.rune":"spell.rune.cast",
 "spell.mana_shield":"spell.special.mana_shield_block",
 "spell.starstrike":"spell.special.starfall",
 "block.crafting_altar.add_ingredient":"misc.craftingaltar.component_added",
 "block.crafting_altar.finish":"misc.craftingaltar.create_spell",
 "block.inscription_table.take_book":"misc.inscriptiontable.take_book",
 "misc.get_knowledge_point":"misc.event.magic_unlocked",
 "misc.magic_level_up":"misc.event.magic_level_up",
 "block.astral_barrier.activate":"misc.gateway.open",
 "block.astral_barrier.reject":"spell.rune.cast",
 "block.everstone.reconstruct":"misc.reconstructor.complete"}
boss={"arcane":"arcane","earth":"earth","ender":"ender",
      "fire":"fire","ice":"winter","life":"life",
      "lightning":"lightning","nature":"nature","water":"water"}
simple={"ambient":"idle","hurt":"hit","death":"death","attack":"attack",
        "flap":"flap","roar":"roar","nova":"nova",
        "flamethrower":"flamethrower","static":"static",
        "launch_arm":"launch_arm","heal":"heal"}
for modern,original in boss.items():
 for modernAction,oldAction in simple.items():
  event="entity."+modern+"_guardian."+modernAction
  value="mob."+original+"guardian."+oldAction
  if modern=="arcane" and modernAction=="attack":
   value="mob.arcaneguardian.spell"
  if modern=="life" and modernAction=="attack":
   value="mob.lifeguardian.summon"
  mapped[event]=value
mapped["entity.lightning_guardian.lightning_rod"]=[
 "mob.lightningguardian.lightning_rod_start",
 "mob.lightningguardian.lightning_rod_1",
 "mob.lightningguardian.lightning_rod_2"]
manifest={"originalJarSha256":sha,"originalOGGs":{},
          "originalPNGs":{},"mappedSoundEvents":{},
          "originalEventsWithoutNewTriggers":[]}
out.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(jar) as old,zipfile.ZipFile(
 out,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as pack:
 events=json.loads(old.read("assets/arsmagica2/sounds.json"))
 available=set()
 for path in old.namelist():
  if path.startswith("assets/arsmagica2/sounds/") and path.endswith(".ogg"):
   suffix=path.removeprefix("assets/arsmagica2/sounds/")
   binary=old.read(path)
   if not binary.startswith(b"OggS"):raise RuntimeError("Corrupt OGG "+path)
   target="assets/arsmagicalegacy/sounds/cp14/original/"+suffix
   pack.writestr(target,binary)
   available.add(suffix.removesuffix(".ogg"))
   manifest["originalOGGs"][target]=hashlib.sha256(binary).hexdigest()
 if len(manifest["originalOGGs"])!=110:
  raise RuntimeError("Expected exactly 110 historical OGG files")
 for dst,src in gui.items():
  binary=old.read("assets/arsmagica2/textures/gui/"+src+".png")
  if not binary.startswith(b"\x89PNG\r\n\x1a\n"):
   raise RuntimeError("Corrupt original GUI "+src)
  target="assets/arsmagicalegacy/textures/gui/"+dst+".png"
  pack.writestr(target,binary)
  manifest["originalPNGs"][target]=hashlib.sha256(binary).hexdigest()
 for dst,src in hud.items():
  binary=old.read("assets/arsmagica2/textures/gui_icons/"+src+".png")
  if not binary.startswith(b"\x89PNG\r\n\x1a\n"):
   raise RuntimeError("Corrupt original HUD "+src)
  target="assets/arsmagicalegacy/textures/hud/"+dst+".png"
  pack.writestr(target,binary)
  manifest["originalPNGs"][target]=hashlib.sha256(binary).hexdigest()
 result={};used=set()
 for name,originalName in sorted(mapped.items()):
  oldnames=[originalName] if isinstance(originalName,str) else originalName
  variants=[]
  for oldname in oldnames:
   if oldname not in events:continue
   for item in events[oldname].get("sounds",[]):
    entry={"name":item} if isinstance(item,str) else item
    reference=entry["name"].split(":")[-1]
    if reference not in available:raise RuntimeError("Original audio missing "+reference)
    new={"name":"arsmagicalegacy:cp14/original/"+reference}
    for k in ("pitch","volume","stream","weight"):
     if k in entry:new[k]=entry[k]
    variants.append(new)
   used.add(oldname)
  if variants:
   result[name]={"replace":True,"sounds":variants,
     "subtitle":"subtitle.arsmagicalegacy."+name}
   manifest["mappedSoundEvents"][name]={"originalNames":oldnames,
                                         "variants":len(variants)}
 manifest["originalEventsWithoutNewTriggers"]=sorted(set(events)-used)
 pack.writestr("assets/arsmagicalegacy/sounds.json",
               json.dumps(result,ensure_ascii=False,indent=2)+"\n")
 pack.writestr("pack.mcmeta",
   json.dumps({"pack":{"pack_format":15,
     "description":"MC Eclipse Ars Magica original 1.10.2 GUI, HUD & 110 sounds"}},
     ensure_ascii=False,indent=2)+"\n")
 pack.writestr("README_CP14.txt",
   "MC Eclipse / Ars Magica – original 1.10.2 asset overlay.\n"
   "Source original-JAR SHA256: "+sha+"\n"
   "All 110 original OGGs (some not triggered by modern mod), "
   "nine original GUIs and four original HUD atlases.\n"
   "Install unextracted into Minecraft 1.20.1 resourcepacks/; "
   "enable ABOVE other Ars Magica resource packs.\n"
   "Needs a compatible CP14+ restored Forge mod for the new audio IDs.\n"
   "Not a mod JAR. Does not fix boss animations, GUI logic or gameplay.\n")
 pack.writestr("CP14_SHA256_MANIFEST.json",
               json.dumps(manifest,ensure_ascii=False,indent=2)+"\n")
if len(manifest["originalPNGs"])!=13:raise RuntimeError("Expected 13 PNG assets")
with zipfile.ZipFile(out) as p:
 corrupted=p.testzip()
 if corrupted:raise RuntimeError("Corrupt resource pack entry "+corrupted)
print("CP14 original 1.20.1 resourcepack:",out,
      "110 OGG / 13 PNG /",len(manifest["mappedSoundEvents"]),"mapped sound entries")
