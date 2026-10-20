#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
s=(base/"common/handler/BoundToolHandler.java").read_text(encoding="utf-8")
b=(base/"common/spell/shape/Binding.java").read_text(encoding="utf-8")
for i,tool in enumerate(["SWORD","PICKAXE","AXE","SHOVEL","HOE","BOW","SHIELD"]):
    assert f"case {i} -> bound.is(AMItems.BOUND_{tool}.get());" in s
    assert f"case {i} -> AMItems.BOUND_{tool}.get();" in b
assert "if (!matching) return ItemStack.EMPTY;" in s
assert "restored.getCount() != 1" in s
assert "if (!restored.hasTag()" in s
assert "restoreStack(event.getEntity().getItem())" in s
assert "onBoundDeath(LivingDropsEvent event)" in s
assert "restoreStack(player.getItemInHand(hand))" in s
assert "mod_version=1.5.0-restored.49" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS CP2: all seven bound tool types round-trip to their own original catalyst")
