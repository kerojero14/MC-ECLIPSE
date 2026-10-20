#!/usr/bin/env python3
"""v0.42 static regression gates for gameplay-safe AM2 Disarm and Blink."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: test_v042_original_disarm_blink.py arsmagica-upstream")

root = Path(sys.argv[1])
components = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/spell/component"
disarm = (components / "Disarm.java").read_text(encoding="utf-8")
blink = (components / "Blink.java").read_text(encoding="utf-8")

for token in (
    "for (InteractionHand hand : InteractionHand.values())",
    "ItemStack held = living.getItemInHand(hand);",
    "if (held.isEmpty()) continue;",
    "held.copy()",
    "dropped.setDefaultPickUpDelay();",
    "if (!level.addFreshEntity(dropped)) return SpellCastResult.EFFECT_FAILED;",
    "living.setItemInHand(hand, ItemStack.EMPTY);",
    "enderman.getCarriedBlock()",
    "enderman.setCarriedBlock(null);",
    "if (level.isClientSide()) return SpellCastResult.SUCCESS;",
):
    assert token in disarm, "Disarm behavior missing: " + token

assert "main != ItemStack.EMPTY" not in disarm
assert "living.getMainHandItem().copy()" not in disarm
assert disarm.index("if (!level.addFreshEntity(dropped))") < disarm.index("living.setItemInHand(hand, ItemStack.EMPTY);")
assert disarm.rindex("if (!level.addFreshEntity(dropped))") < disarm.index("enderman.setCarriedBlock(null);")
assert disarm.count("return SpellCastResult.EFFECT_FAILED;") >= 3

for token in (
    "getModifiedStat(5, SpellPartStats.RANGE",
    "entity.getLookAngle()",
    "for (int step = range; step > 0; step--)",
    "AMMobEffects.ASTRAL_DISTORTION.get()",
    "level.hasChunkAt(position)",
    "level.getWorldBorder().isWithinBounds(position)",
    "entity.getBoundingBox().move(",
    "level.noCollision(entity, destination)",
    "player.connection.teleport(x, y, z, player.getYRot(), player.getXRot())",
    "entity.teleportTo(x, y, z)",
    "entity.fallDistance = 0;",
):
    assert token in blink, "Blink behavior missing: " + token
assert "level.getBlockState(BlockPos.containing(x, y, z)).isAir()" not in blink
assert "target.getEntity().moveTo(x, y, z)" not in blink
assert blink.index("level.noCollision(entity, destination)") < blink.index("player.connection.teleport(")
assert "mod_version=1.5.0-restored.42" in (root / "gradle.properties").read_text(encoding="utf-8")

print("PASS v0.42: no wrong-hand duplication, no client drops, collision-safe Blink and Java player sync")
