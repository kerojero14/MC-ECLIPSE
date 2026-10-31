#!/usr/bin/env python3
"""CP14 v2.74: true original JAR-to-1.20.1 registered SoundEvent map.

Modern upstream contains 70 Forge SoundEvent entries / 78 OGG files;
original user JAR has 89 SoundEvent entries / 110 OGG files. These
counts do not directly correspond; sample aliases differ. If the
verified ORIGINAL_JAR is available, this patch copies the original
event's OGG variants into the MOD resources and rewrites ONLY the
corresponding already-registered modern SoundEvent entry, retaining
its subtitle and playback category where possible.

No original jar supplied in GitHub CI: original events cannot be
copied. Existing modern sound assets are KEPT untouched and report
explicitly marks legacy originals NOT INCLUDED, NOT pretending 1:1.
No new duplicate SoundEvent registration, no silent missing sounds.

Mapping is explicit and conservative; unmatched modern events remain
in modern assets and unmatched legacy events remain documented.
"""
from pathlib import Path
import os,sys,zipfile,hashlib,json
if len(sys.argv)!=2:raise SystemExit("Usage: v274_cp14_original_boss_spell_sound_map.py upstream")
root=Path(sys.argv[1])
assets=root/"src/main/generated/assets/arsmagicalegacy"
soundsFile=assets/"sounds.json"
modern=json.loads(soundsFile.read_text(encoding="utf-8"))
before=set(modern)
map_events={
 # Ancient vanilla→Ars spell IDs remain semantically identical.
 **{f"spell.cast.{a}":f"spell.cast.{a}" for a in (
    "air","arcane","earth","ender","fire","ice","life","lightning",
    "nature","none","water")},
 **{f"spell.loop.{a}":f"spell.loop.{a}" for a in (
    "air","arcane","earth","ender","fire","ice","life","lightning",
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
 # Existing original 1.10.2 wolf and guardian mob types.
}
bosses={
 "arcane":"arcane","earth":"earth","ender":"ender",
 "fire":"fire","ice":"winter","life":"life",
 "lightning":"lightning","nature":"nature","water":"water"}
simple={"ambient":"idle","hurt":"hit","death":"death",
        "attack":"attack","flap":"flap","roar":"roar",
        "nova":"nova","flamethrower":"flamethrower",
        "static":"static","launch_arm":"launch_arm",
        "heal":"heal"}
for modernBoss,oldBoss in bosses.items():
 for currentName,oldName in simple.items():
  target=f"entity.{modernBoss}_guardian.{currentName}"
  originalEvent=f"mob.{oldBoss}guardian.{oldName}"
  # Arcane Guardian cast uses original random spell variants.
  if modernBoss=="arcane" and currentName=="attack":
   originalEvent="mob.arcaneguardian.spell"
  # Life Guardian's historical summon sound is the closest to its
  # modern attack. Do not replace actual heal with summon.
  if modernBoss=="life" and currentName=="attack":
   originalEvent="mob.lifeguardian.summon"
  map_events[target]=originalEvent
map_events["entity.lightning_guardian.lightning_rod"]=[
 "mob.lightningguardian.lightning_rod_start",
 "mob.lightningguardian.lightning_rod_1",
 "mob.lightningguardian.lightning_rod_2"]
# The already-present modern Guardian sounds might use 1..5 variants,
# while original events map them all via the original sounds.json array.

originalPath=os.environ.get("AM2_ORIGINAL_JAR","").strip()
report={"checkpoint":"CP14 sound parity v2.74",
        "originalJarSupplied":bool(originalPath),
        "modernSoundEventsBefore":len(before),
        "originalCopiedFiles":0,"modernSoundEventsMapped":0,
        "sourceModernEventsUnchanged":0,"unmatchedModernEvents":[],
        "unmatchedOriginalEvents":[],"eventMappings":{}}
if originalPath:
 jar=Path(originalPath)
 if not jar.is_file():raise RuntimeError("AM2_ORIGINAL_JAR not found")
 SHA="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
 if hashlib.sha256(jar.read_bytes()).hexdigest()!=SHA:
  raise RuntimeError("Original 1.10.2 user JAR SHA256 mismatch")
 with zipfile.ZipFile(jar) as z:
  original=json.loads(z.read("assets/arsmagica2/sounds.json"))
  used=set()
  for modernEvent,oldEvent in map_events.items():
   if modernEvent not in modern:continue
   events=[oldEvent] if isinstance(oldEvent,str) else oldEvent
   available=[e for e in events if e in original]
   if not available:continue
   names=[]
   for event in available:
    for entry in original[event]["sounds"]:
     # Original 1.10.2 sound entry may be a string or JSON object.
     record=entry if isinstance(entry,dict) else {"name":entry}
     oldpath=record["name"]
     if ":" in oldpath:oldpath=oldpath.split(":",1)[1]
     binary=z.read("assets/arsmagica2/sounds/"+oldpath+".ogg")
     if not binary.startswith(b"OggS"):
      raise RuntimeError("Broken original OGG header: "+oldpath)
     filename="cp14/original/"+oldpath
     dest=assets/"sounds"/(filename+".ogg")
     dest.parent.mkdir(parents=True,exist_ok=True)
     if dest.exists():
      if dest.read_bytes()!=binary:
       raise RuntimeError("Original OGG file path collision "+str(dest))
     else:
      dest.write_bytes(binary)
      report["originalCopiedFiles"]+=1
     obj={"name":"arsmagicalegacy:"+filename,
          "stream":bool(record.get("stream",False))}
     for k in ("volume","pitch","weight"):
      if k in record:obj[k]=record[k]
     names.append(obj)
     used.add(event)
   if not names:continue
   modern[modernEvent]["sounds"]=names
   report["modernSoundEventsMapped"]+=1
   report["eventMappings"][modernEvent]={
     "originalEvents":available,
     "variantCount":len(names)}
  report["unmatchedModernEvents"]=sorted(set(modern)-set(report["eventMappings"]))
  report["unmatchedOriginalEvents"]=sorted(set(original)-used)
  soundsFile.write_text(json.dumps(modern,indent=2,ensure_ascii=False)+"\n",
                        encoding="utf-8")
else:
 report["unmatchedModernEvents"]=sorted(before)
 report["unmatchedOriginalEvents"]=["UNKNOWN_NO_ORIGINAL_JAR"]
report["sourceModernEventsUnchanged"]=len(before)-report["modernSoundEventsMapped"]
if set(modern)!=before:
 raise RuntimeError("CP14 sounds overwrite changed public SoundEvent registry IDs")
(root/"cp14_v274_sound_crosswalk_evidence.json").write_text(
 json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.273")!=1:
 raise RuntimeError("v2.74 must follow v2.73")
props.write_text(s.replace("mod_version=1.5.0-restored.273",
                      "mod_version=1.5.0-restored.274"),encoding="utf-8")
print("CP14 v2.74 original sound crosswalk: "
      +str(report["modernSoundEventsMapped"])+"/"+str(len(before))+
      " modern registered events remapped to REAL original OGGs; "
      +("original JAR enabled" if originalPath else "original JAR ABSENT, existing modern sounds safely preserved"))
