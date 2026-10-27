#!/usr/bin/env python3
"""CP6 v1.12 source gate; assert applied Java is semantically wired.
Not a replacement for a successful Forge compile, GameTest, or Survival run.
"""
from pathlib import Path
import json
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: test_v112_cp6_base_operator_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker"
hab=(src/"FlickerHabitatBlockEntity.java").read_text(encoding="utf-8")
ops=(src/"EclipseFlickerOperators.java").read_text(encoding="utf-8")
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6BaseHabitatGameTests.java").read_text(encoding="utf-8")
checks={
    "light_has_no_fabricated_cost": "EtheriumNetwork.take(level, habitat, 4)" not in ops
        and "if (level.setBlock(at, Blocks.LIGHT.defaultBlockState()" in ops,
    "interdiction_spends_original_5": "EclipseFlickerExtraOperators.originalOperationCost(2)" in ops
        and "EtheriumNetwork.take(level,habitat,6)" not in ops,
    "transport_spends_original_10": "EclipseFlickerExtraOperators.originalOperationCost(0)" in hab
        and "EtheriumNetwork.take(level,pos,5)" not in hab,
    "transport_simulates_before_commit": hab.find("extractItem(i,1,true)")>=0
        and hab.find("extractItem(i,1,true)")<hab.find("extractItem(i,1,false)"),
    "transport_actual_identity_checked": "ItemStack.isSameItemSameTags(preview,moved)" in hab
        and "moved.getCount()!=1" in hab,
    "transport_charges_after_real_withdrawal": hab.find("extractItem(i,1,false)") < hab.find("EtheriumNetwork.take(level,pos,cost)"),
    "transport_rolls_back_failures": hab.count("restoreTransport(source.inventory(),i,")>=2
        and "inventory.insertItem(slot,withdrawn,false)" in hab,
    "transport_bounded_modded_inventory": "Math.min(source.inventory().getSlots(),54)" in hab
        and "Math.min(target.inventory().getSlots(),54)" in hab,
    "light_tests_defined": tests.count("@GameTest(")==4
        and tests.count("public static void ")==4,
    "expected_version": "mod_version=1.5.0-restored.112"
        in (root/"gradle.properties").read_text(encoding="utf-8"),
}
failed=[k for k,v in checks.items() if not v]
if failed:raise RuntimeError("CP6 v1.12 source checks FAILED: "+", ".join(failed))
out=root/"cp6_v112_source_evidence.json"
out.write_text(json.dumps({"checks":checks,"forge_compiled":False,
    "gametests_executed":0,"original_operator_costs":{"item_transport":10,"light":0,"interdiction":5},
    "historical_single_slot_inventory_implemented":False},indent=2)+"\n",encoding="utf-8")
print("PASS CP6 v1.12: 10 static source checks; 4 defined GameTests (unrun)")
