#!/usr/bin/env python3
"""CP6 v1.25 source-only release gate: safe registry/GUI and NBT migration.

No 'COMPLETE' status until Forge compiler, real GameTestServer and 2-player
Survival tests pass. Emits honest evidence file for the release checklist.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v125_cp6_final_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
hab=(src/"common/block/flicker/FlickerHabitatBlockEntity.java").read_text(encoding="utf-8")
lure=(src/"common/block/flicker/FlickerLureBlockEntity.java").read_text(encoding="utf-8")
menu=(src/"common/block/flicker/EclipseFlickerHabitatMenu.java").read_text(encoding="utf-8")
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
names=["EclipseCP6OriginalFlickerGameTests.java",
       "EclipseCP6BaseHabitatGameTests.java",
       "EclipseCP6HabitatSlotGameTests.java",
       "EclipseCP6RealFlickersGameTests.java",
       "EclipseCP6FlickerIntegrationGameTests.java",
       "EclipseCP6HabitatMenuGameTests.java",
       "EclipseCP6FlickerPersistenceGameTests.java"]
checks={
 "one_slot_only":"new ItemStackHandler(1)" in hab and
    "originalOperatorSlot.deserializeNBT" not in hab,
 "nbt_only_index_zero":'stackTag.getByte("Slot")!=0' in hab,
 "nbt_one_stack_only":"candidate.getCount()!=1" in hab,
 "load_never_trust_size":'record.getList("Items",Tag.TAG_COMPOUND)' in hab,
 "no_orphan_light":"block.removeActiveLight();" in hab,
 "real_jar_capture":"extractItem(slot,1,false)" in lure and
    "flicker.discard();" in lure and "remaining.isEmpty()" in lure,
 "gui_bound_to_block":"owner.getLevel().getBlockEntity(at)==owner" in menu,
 "31_in_world_tests_defined":sum((tests/n).read_text(encoding="utf-8").count("@GameTest(")
    for n in names)==31,
 "version_125":"mod_version=1.5.0-restored.125" in
    (root/"gradle.properties").read_text(encoding="utf-8")
}
fail=[k for k,v in checks.items() if not v]
if fail:raise RuntimeError("CP6 v1.25 source gate FAILED: "+repr(fail))
(root/"cp6_v125_source_gate.json").write_text(json.dumps({
  "checks":checks,"source_gate_success":True,
  "forge_build_verified":False,
  "game_tests_defined":31,"game_tests_executed":0,
  "survival_verified":False,"multiplayer_verified":False,
  "cp6_complete":False
},indent=2)+"\n",encoding="utf-8")
print("CP6 source-check passed, 31 Forge GameTests defined but unrun; no verified build")
