#!/usr/bin/env python3
"""CP14 v2.64: audible real machine-state sound events,
no dummy/missing sound paths, no client-side game mutation.

Original 1.10.2 OGG sounds are copied verbatim when the user provides
AM2_ORIGINAL_JAR, verified against user original SHA256.
Without the JAR, registered SoundEvents are mapped to EXISTING
1.20.1 ArsMagicaLegacy event IDs via Minecraft sound reference
(type:"event"), so the mod STILL has functioning sounds in CI.
No binary/sound file redistribution is required in GitHub.
"""
from pathlib import Path
import os,sys,zipfile,hashlib,json
if len(sys.argv)!=2:raise SystemExit("Usage: v264_cp14_astral_everstone_sounds.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/generated/assets/arsmagicalegacy"
def patch(path,a,b):
 p=src/path;s=p.read_text(encoding="utf-8")
 if s.count(a)!=1:raise RuntimeError("CP14 v264 sound Java anchor drift "+path+": "+repr(a))
 p.write_text(s.replace(a,b,1),encoding="utf-8")

patch("common/init/AMSounds.java",
 '    RegistryObject<SoundEvent> MAGIC_LEVEL_UP                   = register("misc.magic_level_up");',
 '''    RegistryObject<SoundEvent> MAGIC_LEVEL_UP                   = register("misc.magic_level_up");
    // CP14 machine and protection events: real server-triggered sound cues.
    RegistryObject<SoundEvent> ASTRAL_BARRIER_ACTIVATE          = register("block.astral_barrier.activate");
    RegistryObject<SoundEvent> ASTRAL_BARRIER_REJECT            = register("block.astral_barrier.reject");
    RegistryObject<SoundEvent> EVERSTONE_RECONSTRUCT           = register("block.everstone.reconstruct");''')

patch("common/block/astral/EclipseAstralBarrierBlockEntity.java",
 '''        if(barrier.active!=paid){barrier.active=paid;barrier.mark();}''',
 '''        if(barrier.active!=paid){
            barrier.active=paid;barrier.mark();
            if(paid)server.playSound(null,pos,
                com.github.minecraftschurlimods.arsmagicalegacy.common.init
                    .AMSounds.ASTRAL_BARRIER_ACTIVATE.get(),
                net.minecraft.sounds.SoundSource.BLOCKS,0.5f,1.0f);
        }''')
patch("common/block/astral/EclipseAstralBarrierTeleportEvents.java",
 '''                event.setCanceled(true);
                be.damageBlockedTeleport(entity);''',
 '''                event.setCanceled(true);
                server.playSound(null,at,
                    com.github.minecraftschurlimods.arsmagicalegacy.common.init
                        .AMSounds.ASTRAL_BARRIER_REJECT.get(),
                    net.minecraft.sounds.SoundSource.BLOCKS,0.8f,0.8f);
                be.damageBlockedTeleport(entity);''')
patch("common/block/everstone/EclipseEverstoneBlockEntity.java",
 '''            if(be.reconstructTimer==0)be.sync();''',
 '''            if(be.reconstructTimer==0){
                be.sync();
                server.playSound(null,pos,
                    com.github.minecraftschurlimods.arsmagicalegacy.common.init
                        .AMSounds.EVERSTONE_RECONSTRUCT.get(),
                    net.minecraft.sounds.SoundSource.BLOCKS,0.55f,0.95f);
            }''')

jsonfile=assets/"sounds.json"
obj=json.loads(jsonfile.read_text(encoding="utf-8"))
original=os.environ.get("AM2_ORIGINAL_JAR","").strip()
sounds={
 "block.astral_barrier.activate":{
  "original":"misc/gateway/open","fallback":"spell.cast.arcane",
  "subtitle":"subtitle.arsmagicalegacy.block.astral_barrier.activate"},
 "block.astral_barrier.reject":{
  "original":"spell/rune/cast","fallback":"spell.rune",
  "subtitle":"subtitle.arsmagicalegacy.block.astral_barrier.reject"},
 "block.everstone.reconstruct":{
  "original":"misc/reconstructor/complete","fallback":"block.crafting_altar.finish",
  "subtitle":"subtitle.arsmagicalegacy.block.everstone.reconstruct"}
}
originUsed=False
if original:
 path=Path(original)
 if not path.is_file():raise RuntimeError("AM2_ORIGINAL_JAR does not exist")
 expect="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
 if hashlib.sha256(path.read_bytes()).hexdigest()!=expect:
  raise RuntimeError("User original JAR SHA mismatch")
 with zipfile.ZipFile(path) as z:
  for event,meta in sounds.items():
   filename="assets/arsmagica2/sounds/"+meta["original"]+".ogg"
   raw=z.read(filename)
   if not raw.startswith(b"OggS"):raise RuntimeError("Invalid original OGG "+filename)
   target=assets/"sounds/cp14"/(event.replace(".","_")+".ogg")
   target.parent.mkdir(parents=True,exist_ok=True)
   if target.exists():raise RuntimeError("CP14 sound asset duplicate")
   target.write_bytes(raw)
   meta["sha256"]=hashlib.sha256(raw).hexdigest()
   meta["sound"]="arsmagicalegacy:cp14/"+event.replace(".","_")
  originUsed=True
for event,meta in sounds.items():
 if event in obj:raise RuntimeError("CP14 sound registration collision: "+event)
 if originUsed:
  sources=[{"name":meta["sound"],"stream":False}]
 else:
  if meta["fallback"] not in obj:
   raise RuntimeError("CP14 fallback sound event missing "+meta["fallback"])
  sources=[{"name":"arsmagicalegacy:"+meta["fallback"],"type":"event"}]
 obj[event]={"sounds":sources,"subtitle":meta["subtitle"]}
jsonfile.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
for lang in ("en_us","de_de"):
 p=root/"src/main/resources/assets/arsmagicalegacy/lang"/(lang+".json")
 data=json.loads(p.read_text(encoding="utf-8"))
 labels=(
  ("Astral Barrier awakens","Astralbarriere aktiviert"),
  ("Astral Barrier blocks teleportation","Astralbarriere blockiert Teleportation"),
  ("Everstone reforms","Everstone stellt sich wieder her"))
 for (event,meta),(en,de) in zip(sounds.items(),labels):
  data[meta["subtitle"]]=en if lang=="en_us" else de
 p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
report={"checkpoint":"CP14 v2.64",
        "events":{k:{"fallback":v["fallback"],"originalPath":v["original"],
                     "sha256":v.get("sha256")} for k,v in sounds.items()},
        "originalOggImported":originUsed,
        "soundBank":"user-original" if originUsed else "existing modern sound-event aliases",
        "forgeGameTestExecuted":False}
(root/"cp14_v264_sound_evidence.json").write_text(
 json.dumps(report,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.263")!=1:
 raise RuntimeError("CP14 v2.64 follows v2.63")
props.write_text(s.replace("mod_version=1.5.0-restored.263",
                           "mod_version=1.5.0-restored.264"),encoding="utf-8")
print("CP14 v2.64 three Forge sound events, exact Original OGG import="+str(originUsed)+
      "; otherwise valid existing sound-event aliases; uncompiled")
