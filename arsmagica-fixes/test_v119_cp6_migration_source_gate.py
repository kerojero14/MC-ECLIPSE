#!/usr/bin/env python3
"""CP6 v1.19 final static source gate (NOT a compiled Forge runtime test).

This gate runs after all CP6 source patches, including legacy NBT hardening.
It supplements the earlier v1.18 asset/registration checks, which must run
before v1.19 changes the deserialization implementation.
"""
from pathlib import Path
import json
import sys
if len(sys.argv)!=2:raise SystemExit(
    "Usage: test_v119_cp6_migration_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
hab=(java/"common/block/flicker/FlickerHabitatBlockEntity.java").read_text(encoding="utf-8")
lure=(java/"common/block/flicker/FlickerLureBlockEntity.java").read_text(encoding="utf-8")
cases={
"exactly_one_slot":"new net.minecraftforge.items.ItemStackHandler(1)" in hab,
"no_unsanitized_deserialize":"control.deserializeNBT(" not in hab,
"legacy_missing_key_guard":'tag.contains("eclipse_flicker_control",net.minecraft.nbt.Tag.TAG_COMPOUND)' in hab,
"reject_foreign_slot":'if(entry.getInt("Slot")!=0)continue;' in hab,
"valid_item_only":'control.isItemValid(0,candidate)' in hab,
"one_item_only":'recovered.setCount(1);' in hab,
"always_restore_one_itemhandler":'control.setStackInSlot(0,recovered)' in hab,
"light_cleanup_requires_server":'if(level.isClientSide)return;' in hab and
    'block.removeActiveLight();' in hab,
"lure_checks_loaded_chunk":'!level.hasChunkAt(neighbor)' in lure,
"save_nbt_present":'control.serializeNBT()' in hab,
"correct_version":"mod_version=1.5.0-restored.119" in (root/"gradle.properties").read_text(encoding="utf-8")
}
expected={
"EclipseCP6OriginalFlickerGameTests.java":5,
"EclipseCP6BaseHabitatGameTests.java":4,
"EclipseCP6JarHabitatGameTests.java":7,
"EclipseCP6TimingGameTests.java":5,
"EclipseCP6HabitatMigrationGameTests.java":4}
test_root=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
counts={}
for name,n in expected.items():
    count=(test_root/name).read_text(encoding="utf-8").count("@GameTest(")
    counts[name]=count
    cases["tests_"+name]=count==n
fails=[k for k,v in cases.items() if not v]
if fails:raise RuntimeError("CP6 v1.19 source gate FAILED: "+", ".join(fails))
evidence={"version":"1.5.0-restored.119","checks":cases,
          "cp6_game_tests_defined":sum(counts.values()),
          "cp6_game_tests_executed":0,
          "java17_forge_compilation_confirmed":False,
          "original_flicker_model_complete":False,
          "dedicated_server_accepted":False,
          "survival_two_players_accepted":False}
(root/"cp6_v119_source_evidence.json").write_text(
    json.dumps(evidence,indent=2)+"\n",encoding="utf-8")
print("PASS CP6 v1.19:",len(cases),"static checks, 25 Forge GameTests defined, zero executed")
