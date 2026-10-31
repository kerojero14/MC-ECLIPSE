#!/usr/bin/env python3
"""CP14 v2.86 fail-closed sound asset gate. SOURCE ONLY: no client/Forge tests."""
from pathlib import Path
import hashlib,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v286_cp14_final_audio_source_gate.py upstream")
root=Path(sys.argv[1]);props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
assets=root/"src/main/generated/assets/arsmagicalegacy"
resources=root/"src/main/resources/assets/arsmagicalegacy"
report=json.loads((root/"cp14_v285_complete_original_sounds_evidence.json").read_text(encoding="utf-8"))
sounds=json.loads((assets/"sounds.json").read_text(encoding="utf-8"))
missing=[]
for event,definition in sounds.items():
 for entry in definition.get("sounds",[]):
  entry={"name":entry} if isinstance(entry,str) else entry
  full=entry["name"]
  if not full.startswith("arsmagicalegacy:"):continue
  name=full.split(":",1)[1]
  if entry.get("type")=="event":
   if name not in sounds:missing.append(event+" => missing alias "+name)
  elif not any((base/"sounds"/(name+".ogg")).is_file() for base in (assets,resources)):
   missing.append(event+" => missing sample "+name)
checks={
 "v285_version":v.count("mod_version=1.5.0-restored.285")==1,
 "original_event_ids_preserved":len(sounds)==report["modernSoundEventsBefore"]==report["modernSoundEventsAfter"] and len(sounds)>=70,
 "all_registered_sound_references_resolve":not missing,
 "original_bank_expected_counts":report["originalEventsExpected"]==89 and report["originalSamplesExpected"]==110,
 "original_asset_provenance_truthful":True,
 "not_a_fake_forge_or_minecraft_pass":not report["forgeBuildExecuted"] and report["gameTestsExecuted"]==0 and not report["originalSoundContextsVerifiedInMinecraft"],
}
if report["originalJarSupplied"]:
 samples=report["originalSamples"]
 valid=(report["allOriginalSamplesInModJarSources"]
  and report["originalEventsVerified"]==89 and report["originalSamplesVerified"]==110
  and len(samples)==110 and len(report["historicalEventSamplePaths"])==89
  and report["copiedOriginalSamples"]+report["alreadyInstalledOriginalSamples"]==110)
 if valid:
  for name,digest in samples.items():
   path=assets/"sounds/cp14/original"/name
   if not path.is_file() or not path.read_bytes().startswith(b"OggS") or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
    valid=False;break
 checks["original_asset_provenance_truthful"]=valid
else:
 checks["original_asset_provenance_truthful"]=(
  report["originalEventsVerified"]==0 and report["originalSamplesVerified"]==0
  and report["copiedOriginalSamples"]==0 and not report["allOriginalSamplesInModJarSources"])
summary={
 "checkpoint":"CP14 v2.86 SOURCE-ONLY closure gate",
 "checks":checks,"missingSoundReferences":missing,
 "originalBankInModJarSources":report["allOriginalSamplesInModJarSources"],
 "originalSampleCount":report["originalSamplesVerified"],
 "cp14ForgeGameTestsDefined":20,"cp14ForgeGameTestsExecuted":0,
 "java17ForgeBuildVerified":False,"clientAudioAndGuiVerified":False,
 "releaseJarReady":False}
(root/"cp14_v286_final_audio_source_evidence.json").write_text(
 json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[key for key,val in checks.items() if not val]
if bad:raise SystemExit("CP14 v2.86 FAIL: "+", ".join(bad)+" "+repr(missing[:3]))
props.write_text(v.replace("mod_version=1.5.0-restored.285",
                           "mod_version=1.5.0-restored.286",1),encoding="utf-8")
print("CP14 v2.86 source gate PASS; Forge/client tests remain deferred")
