#!/usr/bin/env python3
"""CP14 v2.85: bundle all historical sound samples only from the verified
user-supplied original JAR. This is SOURCE work, not a Forge/client test.
The original JAR is never committed; no SoundEvent ID is invented.
AM2_ORIGINAL_JAR=/path/to/ArsMagica2-1.10.2-1.5.1-19.jar is optional.
"""
from pathlib import Path
import sys,os,zipfile,hashlib,json

if len(sys.argv)!=2:raise SystemExit("Usage: v285_cp14_original_110_sound_jar_integration.py upstream")
root=Path(sys.argv[1]);props=root/"gradle.properties"
version=props.read_text(encoding="utf-8")
old_version="mod_version=1.5.0-restored.284"
if version.count(old_version)!=1:raise RuntimeError("CP14 v2.85 requires v2.84")
assets=root/"src/main/generated/assets/arsmagicalegacy"
sounds_file=assets/"sounds.json"
sounds=json.loads(sounds_file.read_text(encoding="utf-8"))
if not isinstance(sounds,dict) or len(sounds)<70:raise RuntimeError("Modern sound registry missing")
before=sorted(sounds)
sha="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
original=os.environ.get("AM2_ORIGINAL_JAR","").strip()
report={
 "checkpoint":"CP14 v2.85 complete user-original sound bank",
 "originalJarSupplied":bool(original),"originalJarSha256Expected":sha,
 "originalEventsExpected":89,"originalSamplesExpected":110,
 "originalEventsVerified":0,"originalSamplesVerified":0,
 "copiedOriginalSamples":0,"alreadyInstalledOriginalSamples":0,
 "allOriginalSamplesInModJarSources":False,
 "modernSoundEventsBefore":len(sounds),"modernSoundEventsAfter":len(sounds),
 "originalSamples":{},"historicalEventSamplePaths":{},
 "originalSoundContextsVerifiedInMinecraft":False,
 "forgeBuildExecuted":False,"gameTestsExecuted":0,
}
if original:
 jar=Path(original).expanduser().resolve()
 if not jar.is_file() or hashlib.sha256(jar.read_bytes()).hexdigest()!=sha:
  raise RuntimeError("AM2_ORIGINAL_JAR missing or SHA-256 mismatch")
 with zipfile.ZipFile(jar) as z:
  original_sounds=json.loads(z.read("assets/arsmagica2/sounds.json"))
  prefix="assets/arsmagica2/sounds/"
  source_paths=sorted(p for p in z.namelist() if p.startswith(prefix) and p.endswith(".ogg"))
  if len(original_sounds)!=89 or len(source_paths)!=110 or len(set(source_paths))!=110:
   raise RuntimeError("Original sound inventory changed")
  available={p[len(prefix):-4] for p in source_paths}
  referenced=set()
  for event,data in sorted(original_sounds.items()):
   event_samples=[]
   for record in data["sounds"]:
    entry={"name":record} if isinstance(record,str) else record
    name=entry["name"].split(":",1)[-1]
    if name not in available:raise RuntimeError("Historical missing sound "+event)
    event_samples.append(name);referenced.add(name)
   report["historicalEventSamplePaths"][event]=event_samples
  if referenced!=available:raise RuntimeError("Historical sound events do not cover 110 files")
  destination=assets/"sounds/cp14/original"
  for source in source_paths:
   name=source[len(prefix):];binary=z.read(source)
   if not binary.startswith(b"OggS"):raise RuntimeError("Broken OGG: "+source)
   target=destination/name
   target.parent.mkdir(parents=True,exist_ok=True)
   if target.exists():
    if target.read_bytes()!=binary:raise RuntimeError("Original OGG collision: "+name)
    report["alreadyInstalledOriginalSamples"]+=1
   else:
    target.write_bytes(binary);report["copiedOriginalSamples"]+=1
   report["originalSamples"][name]=hashlib.sha256(binary).hexdigest()
  report["originalEventsVerified"]=89
  report["originalSamplesVerified"]=110
  report["allOriginalSamplesInModJarSources"]=True
else:
 report["mode"]="modern_fallback_original_jar_not_provided"
if sorted(json.loads(sounds_file.read_text(encoding="utf-8")))!=before:
 raise RuntimeError("CP14 may not alter registered sound event IDs")
report["mode"]="complete_historical_110_ogg_in_generated_mod_resources" if original else report["mode"]
(root/"cp14_v285_complete_original_sounds_evidence.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
props.write_text(version.replace(old_version,"mod_version=1.5.0-restored.285",1),encoding="utf-8")
print("CP14 v2.85:",report["originalSamplesVerified"],"/110 historical OGGs; no new SoundEvent IDs; SOURCE ONLY")
