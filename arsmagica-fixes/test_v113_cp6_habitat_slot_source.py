#!/usr/bin/env python3
"""CP6 v1.13: verify one historical habitat slot and lifecycle in source."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v113_cp6_habitat_slot_source.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker"
s=(base/"FlickerHabitatBlockEntity.java").read_text(encoding="utf-8")
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6HabitatSlotGameTests.java").read_text(encoding="utf-8")
checks={
    "one_slot":"new ItemStackHandler(1)" in s,
    "one_item_only":"getSlotLimit(int slot) { return 1; }" in s,
    "reject_unregistered_items":"stack.getItem() instanceof FlickerFocusItem" in s,
    "real_capability":"cap == ForgeCapabilities.ITEM_HANDLER" in s,
    "capability_invalidated":"operatorCapability.invalidate();" in s,
    "capability_revived":"operatorCapability=LazyOptional.of(() -> originalOperatorSlot);" in s,
    "save_slot":"tag.put(\"eclipse_flicker_single_slot\", originalOperatorSlot.serializeNBT())" in s,
    "reload_slot":"originalOperatorSlot.deserializeNBT(" in s,
    "four_forge_tests":tests.count("@GameTest(")==4,
    "version":"mod_version=1.5.0-restored.113" in (root/"gradle.properties").read_text(encoding="utf-8"),
}
if not all(checks.values()):
    raise RuntimeError("CP6 v1.13 source gate failed: "+str([x for x in checks if not checks[x]]))
print("PASS CP6 v1.13: persisted one-slot operator capability + 4 unexecuted Forge GameTests")
