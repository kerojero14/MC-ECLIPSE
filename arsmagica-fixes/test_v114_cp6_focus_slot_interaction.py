#!/usr/bin/env python3
"""CP6 v1.14 Focus placement and return source assertions; not Java execution."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v114_cp6_focus_slot_interaction.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker"
block=(src/"FlickerBlock.java").read_text(encoding="utf-8")
hab=(src/"FlickerHabitatBlockEntity.java").read_text(encoding="utf-8")
checks={
"slot_is_not_decorative":"slot.insertItem(0,one,false)" in block,
"only_one_focus_deposited":"one.setCount(1)" in block,
"no_free_survival_items":"held.shrink(1)" in block,
"retrieval_by_sneak":"player.isShiftKeyDown() && held.isEmpty()" in block and "slot.extractItem(0,1,false)" in block,
"safe_drops_at_break":"popResource(level,pos,stored)" in block,
"light_cleared_on_extract":"habitat.removeActiveLight();\n                var removed" in block,
"no_ghost_operator":'if (installed.isEmpty() || !(installed.getItem() instanceof FlickerFocusItem))' in hab,
"operator_matches_item":"block.setOperatorMode(active)" in hab,
"persisted_one_slot":"originalOperatorSlot.serializeNBT()" in hab,
"version":"mod_version=1.5.0-restored.114" in (root/"gradle.properties").read_text(encoding="utf-8"),
}
bad=[n for n,b in checks.items() if not b]
if bad:raise RuntimeError("CP6 v114 source gate FAIL: "+repr(bad))
print("PASS CP6 v1.14: 10 static Focus interaction checks, Java build and real world gameplay still pending")
