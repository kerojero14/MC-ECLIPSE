#!/usr/bin/env python3
"""Paket 2 final source gate CP3+CP9 v2.94.
Verify all ten rare Guardian rewards (including CP12 Air Sled) and
two historical Water Guardian clone stages. No Forge or game tests run.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v294_cp3_cp9_paket2_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/entities"
guardian=(src/"common/entity/WaterGuardian.java").read_text(encoding="utf-8")
test=src/"test/EclipseCP9Paket2GameTests.java"
tests=test.read_text(encoding="utf-8") if test.is_file() else ""
rewards={
 "air":"air_sled","arcane":"arcane_guardian_spellbook",
 "earth":"earth_armor","ender":"ender_boots",
 "fire":"fire_ears","ice":"winter_arm",
 "life":"life_ward","lightning":"lightning_charm",
 "nature":"nature_scythe","water":"water_orbs",
}
non_player={"earth","ice","water"}
checks={
 "original_cp3_gate_evidence_generated":(root/"cp3_v291_recipe_integrity_evidence.json").is_file(),
 "water_clone_master_uuid_save_and_load":all(s in guardian for s in (
  'putUUID("CP9CloneMaster",id)',
  'hasUUID("CP9CloneMaster")',
  'server.getEntity(cp9SavedCloneMaster)',
  'restored.cp9AttachRestoredClone(this)',
  'cp9CloneMasterRestoreTicks>100')),
 "water_clone_does_not_force_chunk_load":"getChunk(" not in guardian,
 "original_clone_uber_attack_still_triggered":"master.primeUberSpin();" in guardian,
 "three_server_safe_cp9_FForge_Gametests":tests.count('@GameTest(template="empty"')==3 and "net.minecraft.client." not in tests,
 "real_air_sled_registered":'ITEMS.register("air_sled"' in (src/"common/init/AMItems.java").read_text(encoding="utf-8"),
}
for boss,item in rewards.items():
 file=loot/(boss+"_guardian.json")
 if not file.is_file():
  checks["rare_"+boss]=False;continue
 pools=json.loads(file.read_text(encoding="utf-8")).get("pools",[])
 rare=[pool for pool in pools if any(entry.get("name")=="arsmagicalegacy:"+item
  for entry in pool.get("entries",[]))]
 if len(rare)!=1:
  checks["rare_"+boss]=False;continue
 conditions=rare[0].get("conditions",[])
 chance=[x for x in conditions if x.get("condition")=="minecraft:random_chance"]
 player=[x for x in conditions if x.get("condition")=="minecraft:killed_by_player"]
 expected_player=boss not in non_player
 entries=[x for x in rare[0]["entries"] if x.get("name")=="arsmagicalegacy:"+item]
 nbt=entries[0].get("functions",[]) if entries else []
 checks["rare_"+boss]=(len(pools)==3 and rare[0].get("rolls")==1
  and len(chance)==1 and chance[0].get("chance")==0.30
  and bool(player)==expected_player
  and any(x.get("function")=="minecraft:set_nbt"
    and "cp11Soulbound" in x.get("tag","") for x in nbt))
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
checks["patch_version_v293"]=v.count("mod_version=1.5.0-restored.293")==1
report={
 "checkpoint":"Paket 2 CP3+CP9 v2.94 SOURCE ONLY",
 "checks":checks,
 "rareGuardianRewardsWithConfigured30Percent":sum(checks.get("rare_"+name,False) for name in rewards),
 "allTenOriginalGuardianLootTablesVerifiedInGeneratedData":all(checks.get("rare_"+name,False) for name in rewards),
 "newCp9GameTestsDefined":3,"newCp9GameTestsExecuted":0,
 "java17ForgeCompileVerified":False,"dedicatedServerVerified":False,
 "guardianCombatInMinecraftVerified":False,"cp3SurvivalAltarVerified":False,
 "releaseJarReady":False}
(root/"cp3_cp9_v294_paket2_source_evidence.json").write_text(
 json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
failed=[name for name,result in checks.items() if not result]
if failed:raise RuntimeError("CP3+CP9 v2.94 source gate FAIL: "+", ".join(failed))
props.write_text(v.replace("mod_version=1.5.0-restored.293",
                           "mod_version=1.5.0-restored.294",1),encoding="utf-8")
print("CP3+CP9 v2.94 SOURCE PASS: 10 rare Guardian loot tables, 3 new Forge GameTests DEFINED not executed")
