#!/usr/bin/env python3
"""Static merged-source regression for restored tool interactions."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
tools=(base/"common/item/BoundTools.java").read_text(encoding="utf-8")
handler=(base/"common/handler/BoundToolHandler.java").read_text(encoding="utf-8")
for name in ("Pickaxe","Axe","Shovel"):
    start=tools.index(f"public static final class {name} extends ")
    end=tools.index("public static final class ",start+20)
    code=tools[start:end]
    assert "InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand)" in code,name
    assert "BoundToolHandler.onBoundToolRightClick(held, level, player)" in code,name
    assert "onBoundToolMined(stack, level, pos, miner)" in code,name
assert handler.count("public static boolean onBoundToolRightClick(")==1
assert "stack.getItem() instanceof BoundTools.Pickaxe" in handler
assert "stack.getItem() instanceof BoundTools.Axe" in handler
assert "stack.getItem() instanceof BoundTools.Shovel" in handler
assert "level.isClientSide() || player.isShiftKeyDown()" in handler
assert "restoreStack(stack).isEmpty()" in handler
assert "player.pick(4d, 1f, false)" in handler
assert "ProjectileUtil.getEntityHitResult(" in handler
assert "candidate.isPickable(), (float) maxDistance2);" in handler
assert "candidate != player && candidate instanceof LivingEntity" in handler
assert "HitResult.Type.MISS" in handler
assert "invokeAdditional(player, stack, hit);" in handler
assert "invokeOriginalSpell(player, restoreStack(held), hit);" in handler
assert "Boolean.TRUE.equals(APPLYING.get())" in handler
assert "mod_version=1.5.0-restored.50" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS CP2: original right-click target/cast hooks, no sneak activation, no duplicate classes")
