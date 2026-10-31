#!/usr/bin/env python3
"""Paket 3 CP10+CP12 v2.99 fail-closed SOURCE checkpoint.

Counts tests that Forge can actually DISCOVER from main Java, verifies
two real mechanic patches, and preserves upstream source registries.
No actual GameTest, Forge compile, Survival or MP runtime claim.
"""
from pathlib import Path
import json,sys,re
if len(sys.argv)!=2:
 raise SystemExit("Usage: v299_cp10_cp12_paket3_source_gate.py upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
old=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
files={
 "cp10Creature":("test/EclipseCP10CreatureGameTests.java",6),
 "cp10Completion":("test/EclipseCP10CompletionGameTests.java",7),
 "cp10Mage":("test/EclipseCP10MageGameTests.java",5),
 "paket3":("common/entity/EclipsePaket3EntityGameTests.java",4)
}
mage=(java/"common/entity/EclipseMageCombat.java").read_text(encoding="utf-8")
broom=(java/"common/entity/EclipseMagicBroom.java").read_text(encoding="utf-8")
registry=(java/"common/init/AMEntities.java").read_text(encoding="utf-8")
checks={
 "new_version_298":"mod_version=1.5.0-restored.298" in (root/"gradle.properties").read_text(encoding="utf-8"),
 "mage_can_upgrade_after_level15":all(x in mage for x in (
    "bookTier()<2", "cp10PromoteTierFromPlayerLevel(max)",
    "int candidate=playerLevel>=30?2:playerLevel>=15?1:0;",
    "if(candidate>bookTier())entityData.set(BOOK_TIER,candidate);")),
 "mage_tier_saved_to_NBT":'tag.putInt("cp10MageBookTier",bookTier());' in mage,
 "broom_rejects_duplicate_slot":all(x in broom for x in (
    "boolean[] restored=new boolean[SLOT_COUNT];",
    'item.contains("Slot",Tag.TAG_BYTE)',
    "slot>=SLOT_COUNT || restored[slot]")),
 "broom_rejects_overstack":all(x in broom for x in (
    "decoded.getCount()>Math.min(decoded.getMaxStackSize(),",
    "items.getMaxStackSize()))continue;")),
 "broom_owner_chest_save_still_present":all(x in broom for x in (
    'tag.putLong("cp12ChestPos",chestPos.asLong());',
    'tag.putUUID("cp12Owner",owner);',
    'tag.put("cp12BroomInventory",stacks);')),
 "one_actual_mage_entity_registration":all(
    len(re.findall(r'ENTITY_TYPES\.register\("'+name+r'"',registry))==1
    for name in ("light_mage","dark_mage","mage_villager")),
 "one_actual_transport_entity_registration":all(
    len(re.findall(r'ENTITY_TYPES\.register\("'+name+r'"',registry))==1
    for name in ("air_sled","magic_broom")),
}
for key,(filename,count) in files.items():
 p=java/filename
 contents=p.read_text(encoding="utf-8") if p.is_file() else ""
 checks[key+"_discoverable"]=(contents.count("@GameTest(")==count
     and '@GameTestHolder("arsmagicalegacy")' in contents)
 if key!="paket3":
  checks[key+"_no_duplicate_test_copy"]=not (old/Path(filename).name).exists()
checks["all_18_cp10_plus_4_paket3_tests_discoverable"]=all(
 checks[key+"_discoverable"] for key in files)
report={
 "checkpoint":"Paket 3 CP10+CP12 v2.99 SOURCE ONLY",
 "sourceChecks":checks,
 "cp10ExistingTestsNowDiscoverable":18,
 "cp10Cp12NewGameTestsDefined":4,
 "newGameTestsExecuted":0,
 "cp12OlderGameTestsDefined":46,
 "originalCreepsAndFlickerStillNeedClientParity":True,
 "java17ForgeCompiled":False,"dedicatedServerPassed":False,
 "twoPlayerSurvivalPassed":False,"readyForFinalJar":False,
}
(root/"cp10_cp12_v299_paket3_source_evidence.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[name for name,ok in checks.items() if not ok]
if bad:raise RuntimeError("CP10+CP12 v2.99 SOURCE gate failed: "+", ".join(bad))
p=root/"gradle.properties";v=p.read_text(encoding="utf-8")
p.write_text(v.replace("mod_version=1.5.0-restored.298",
                       "mod_version=1.5.0-restored.299",1),encoding="utf-8")
print("Paket3 v2.99 CP10+CP12 source check complete; 18 previously hidden CP10 Forge tests staged, four added, zero executed")
