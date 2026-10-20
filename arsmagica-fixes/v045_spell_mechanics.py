#!/usr/bin/env python3
"""CP3/CP5 mechanics parity: Summon ownership + atomic AM2 Transplace.

Run on the patched 1.20.1 checkout after v0.44. Validates the real source
anchors and refuses to silently replace an unexpected version.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: v045_spell_mechanics.py arsmagica-upstream")
root = Path(sys.argv[1])
src = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def replace_one(file, old, new):
    p = src / file
    data = p.read_text(encoding="utf-8")
    if data.count(old) != 1:
        raise RuntimeError(f"CP mechanics source anchor changed ({data.count(old)} hits): {file} : {old[:90]!r}")
    p.write_text(data.replace(old, new, 1), encoding="utf-8")

transplace = src / "common/spell/component/Transplace.java"
original = transplace.read_text(encoding="utf-8")
for marker in ("class Transplace extends AbstractComponent",
               "target.getEntity().teleportTo(casterPos.x(), casterPos.y(), casterPos.z());",
               "caster.teleportTo(targetPos.x(), targetPos.y(), targetPos.z());"):
    if marker not in original:
        raise RuntimeError("Transplace unexpected upstream code: " + marker)
transplace.write_text("package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;\n\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;\nimport com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects;\nimport net.minecraft.core.BlockPos;\nimport net.minecraft.server.level.ServerPlayer;\nimport net.minecraft.tags.FluidTags;\nimport net.minecraft.world.entity.Entity;\nimport net.minecraft.world.entity.LivingEntity;\nimport net.minecraft.world.level.Level;\nimport net.minecraft.world.phys.AABB;\nimport net.minecraft.world.phys.BlockHitResult;\nimport net.minecraft.world.phys.EntityHitResult;\nimport net.minecraft.world.phys.Vec3;\nimport org.jetbrains.annotations.Nullable;\n\nimport java.util.List;\n\n/**\n * AM2 Transplace: swaps both entities atomically rather than moving the\n * caster first and leaving targets behind on a failed second teleport.\n * Uses block-shape collisions rather than entity collisions: each actor is\n * legitimately standing at the other's destination during a swap.\n */\npublic class Transplace extends AbstractComponent {\n    private static boolean safeDestination(Level level, Entity moving, Vec3 destination) {\n        if (!Double.isFinite(destination.x) || !Double.isFinite(destination.y)\n                || !Double.isFinite(destination.z)) return false;\n        if (destination.y < level.getMinBuildHeight() ||\n                destination.y + moving.getBbHeight() >= level.getMaxBuildHeight())\n            return false;\n        BlockPos feet = BlockPos.containing(destination);\n        if (!level.hasChunkAt(feet) || !level.hasChunkAt(feet.above())\n                || !level.getWorldBorder().isWithinBounds(feet)) return false;\n        if (level.getFluidState(feet).is(FluidTags.LAVA)\n                || level.getFluidState(feet.above()).is(FluidTags.LAVA))\n            return false;\n        AABB box = moving.getBoundingBox().move(\n                destination.x - moving.getX(),\n                destination.y - moving.getY(),\n                destination.z - moving.getZ());\n        // Block-only collision testing is essential for two occupied endpoints.\n        return !level.getBlockCollisions(moving, box).iterator().hasNext();\n    }\n\n    private static void teleport(Entity entity, Vec3 destination) {\n        if (entity instanceof ServerPlayer player)\n            player.connection.teleport(destination.x, destination.y, destination.z,\n                    player.getYRot(), player.getXRot());\n        else\n            entity.teleportTo(destination.x, destination.y, destination.z);\n        entity.fallDistance = 0;\n    }\n\n    @Override\n    public SpellCastResult invoke(ISpell spell, LivingEntity caster, @Nullable Entity directEntity,\n                                  Level level, List<ISpellModifier> modifiers,\n                                  EntityHitResult target, int index, int ticksUsed) {\n        Entity victim = target.getEntity();\n        if (victim == caster || victim.isRemoved() || !victim.isAlive()\n                || caster.hasEffect(AMMobEffects.ASTRAL_DISTORTION.get())\n                || victim instanceof LivingEntity living\n                    && living.hasEffect(AMMobEffects.ASTRAL_DISTORTION.get()))\n            return SpellCastResult.EFFECT_FAILED;\n        if (level != caster.level() || level != victim.level())\n            return SpellCastResult.EFFECT_FAILED;\n        Vec3 casterPos = caster.position();\n        Vec3 victimPos = victim.position();\n        if (!safeDestination(level, caster, victimPos)\n                || !safeDestination(level, victim, casterPos))\n            return SpellCastResult.EFFECT_FAILED;\n        if (level.isClientSide()) return SpellCastResult.SUCCESS;\n\n        // Validation is complete before any mutation. Never sync a player by\n        // Entity#moveTo() or leave one of the participants in old position.\n        teleport(caster, victimPos);\n        teleport(victim, casterPos);\n        return SpellCastResult.SUCCESS;\n    }\n\n    @Override\n    public SpellCastResult invoke(ISpell spell, LivingEntity caster, @Nullable Entity directEntity,\n                                  Level level, List<ISpellModifier> modifiers,\n                                  BlockHitResult target, int index, int ticksUsed) {\n        return SpellCastResult.EFFECT_FAILED;\n    }\n}\n", encoding="utf-8")

# The 1.7.10 AM2 Summon explicitly refuses to summon on a summoned target.
# The earlier port missed this, allowing spell-on-minion spam.
replace_one("common/spell/component/Summon.java",
    '        return summon(spell, caster, level, modifiers,\n'
    '                target.getLocation().add(0, 0.2d, 0), target, index);',
    '        if (target.getEntity() instanceof net.minecraft.world.entity.Mob mob\n'
    '                && mob.getPersistentData().hasUUID(EclipseOriginalSummonManager.OWNER_KEY))\n'
    '            return SpellCastResult.EFFECT_FAILED;\n'
    '        return summon(spell, caster, level, modifiers,\n'
    '                target.getLocation().add(0, 0.2d, 0), target, index);')

# Owned summons must be on their owner's faction. A monster's target
# selection can retarget allied summons even if the owner is protected.
replace_one("common/spell/EclipseOriginalSummonManager.java",
    '        if (mob.getTarget() == owner) mob.setTarget(null);',
    '        if (mob.getTarget() == owner || (mob.getTarget() != null\n'
    '                && mob.getTarget().getPersistentData().hasUUID(OWNER_KEY)\n'
    '                && ownerId.equals(mob.getTarget().getPersistentData().getUUID(OWNER_KEY))))\n'
    '            mob.setTarget(null);')
replace_one("common/spell/EclipseOriginalSummonManager.java",
    '                mob.getPersistentData().getUUID(OWNER_KEY))) {\n'
    '            event.setCanceled(true);',
    '                mob.getPersistentData().getUUID(OWNER_KEY))) {\n'
    '            event.setCanceled(true);')
# Additional guard before allowing owned summons to hurt their owner's other
# summoned mobs. Keep owner protection from v0.40 unchanged.
replace_one("common/spell/EclipseOriginalSummonManager.java",
    '    public static void onLivingAttack(LivingAttackEvent event) {\n'
    '        Entity attacker = event.getSource().getEntity();',
    '    public static void onLivingAttack(LivingAttackEvent event) {\n'
    '        Entity attacker = event.getSource().getEntity();\n'
    '        if (attacker instanceof Mob ally\n'
    '                && ally.getPersistentData().hasUUID(OWNER_KEY)\n'
    '                && event.getEntity() instanceof Mob defender\n'
    '                && defender.getPersistentData().hasUUID(OWNER_KEY)\n'
    '                && ally.getPersistentData().getUUID(OWNER_KEY).equals(\n'
    '                        defender.getPersistentData().getUUID(OWNER_KEY))) {\n'
    '            event.setCanceled(true);\n'
    '            return;\n'
    '        }')
props = root / "gradle.properties"
data = props.read_text(encoding="utf-8")
if data.count("mod_version=1.5.0-restored.44") != 1:
    raise RuntimeError("CP mechanics requires 1.5.0-restored.44 baseline")
props.write_text(data.replace("mod_version=1.5.0-restored.44",
                              "mod_version=1.5.0-restored.45"), encoding="utf-8")
print("PASS v0.45: original summon-target exclusion, owner-faction protection and atomic Transplace")
