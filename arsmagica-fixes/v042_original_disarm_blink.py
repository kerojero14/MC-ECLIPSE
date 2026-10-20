#!/usr/bin/env python3
"""v0.42: repair original AM2 Disarm and make Blink's forward teleport collision-safe.

This patch is applied after v0.41 to the temporary Forge 1.20.1 checkout.
It deliberately does not alter original spell registrations or any mod ID.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: v042_original_disarm_blink.py arsmagica-upstream")
checkout = Path(sys.argv[1])
java = checkout / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/spell/component"

def replace_component(name, old_markers, source):
    path = java / (name + ".java")
    before = path.read_text(encoding="utf-8")
    if "public class " + name + " extends AbstractComponent" not in before:
        raise RuntimeError("Unexpected spell source: " + str(path))
    for marker in old_markers:
        if marker not in before:
            raise RuntimeError("Expected original " + name + " behavior missing: " + marker)
    path.write_text(source.strip() + "\n", encoding="utf-8")

replace_component("Disarm",
    ["main != ItemStack.EMPTY", "ItemStack off = living.getMainHandItem().copy()",
     "enderman.setCarriedBlock(null)"],
    """package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;

import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.EnderMan;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/** Original AM2 Disarm: one real hand at a time, then carried Enderman blocks.
 * An empty copied ItemStack is not reference-equal to ItemStack.EMPTY.
 * Mutations belong on the logical server; clearing a hand happens only if the
 * dropped entity was actually added, preserving NBT and avoiding lost items.
 */
public class Disarm extends AbstractComponent {
    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster,
                                  @Nullable Entity directEntity, Level level,
                                  List<ISpellModifier> modifiers, EntityHitResult target,
                                  int index, int ticksUsed) {
        Entity victim = target.getEntity();
        if (victim instanceof LivingEntity living) {
            for (InteractionHand hand : InteractionHand.values()) {
                ItemStack held = living.getItemInHand(hand);
                if (held.isEmpty()) continue;
                if (level.isClientSide()) return SpellCastResult.SUCCESS;
                ItemEntity dropped = new ItemEntity(level, victim.getX(),
                        victim.getY() + 0.5d, victim.getZ(), held.copy());
                dropped.setDefaultPickUpDelay();
                if (!level.addFreshEntity(dropped)) return SpellCastResult.EFFECT_FAILED;
                living.setItemInHand(hand, ItemStack.EMPTY);
                return SpellCastResult.SUCCESS;
            }
        }
        if (victim instanceof EnderMan enderman) {
            BlockState carried = enderman.getCarriedBlock();
            if (carried == null) return SpellCastResult.EFFECT_FAILED;
            if (level.isClientSide()) return SpellCastResult.SUCCESS;
            ItemStack block = new ItemStack(carried.getBlock());
            if (block.isEmpty()) return SpellCastResult.EFFECT_FAILED;
            ItemEntity dropped = new ItemEntity(level, victim.getX(),
                    victim.getY() + 0.5d, victim.getZ(), block);
            dropped.setDefaultPickUpDelay();
            if (!level.addFreshEntity(dropped)) return SpellCastResult.EFFECT_FAILED;
            enderman.setCarriedBlock(null);
            enderman.setTarget(caster);
            return SpellCastResult.SUCCESS;
        }
        return SpellCastResult.EFFECT_FAILED;
    }

    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster,
                                  @Nullable Entity directEntity, Level level,
                                  List<ISpellModifier> modifiers, BlockHitResult target,
                                  int index, int ticksUsed) {
        return SpellCastResult.EFFECT_FAILED;
    }
}
""")

replace_component("Blink",
    ["double oldX = entity.getX(), oldY = entity.getEyeY()",
     "level.getBlockState(BlockPos.containing(x, y, z)).isAir()",
     "target.getEntity().moveTo(x, y, z)"],
    """package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.SpellPartStats;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/** AM2 Blink keeps its forward-facing through-wall destination search.
 * Unlike a two-air-block test, real entity collision checks prevent trapping
 * large targets in walls, floors, partial blocks or unloaded destinations.
 */
public class Blink extends AbstractComponent {
    public Blink() {
        super(SpellPartStats.RANGE);
    }

    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster,
                                  @Nullable Entity directEntity, Level level,
                                  List<ISpellModifier> modifiers, EntityHitResult target,
                                  int index, int ticksUsed) {
        Entity entity = target.getEntity();
        if (caster.hasEffect(AMMobEffects.ASTRAL_DISTORTION.get())
                || entity instanceof LivingEntity living
                    && living.hasEffect(AMMobEffects.ASTRAL_DISTORTION.get()))
            return SpellCastResult.EFFECT_FAILED;
        if (level.isClientSide()) return SpellCastResult.SUCCESS;

        int range = Math.max(1, Math.round(ArsMagicaAPI.get().getSpellHelper()
                .getModifiedStat(5, SpellPartStats.RANGE, modifiers, spell,
                        caster, target, index) * 4));
        Vec3 look = entity.getLookAngle();
        double fromX = entity.getX(), fromY = entity.getY(), fromZ = entity.getZ();
        for (int step = range; step > 0; step--) {
            double x = fromX + look.x * step;
            double y = fromY + look.y * step;
            double z = fromZ + look.z * step;
            if (y < level.getMinBuildHeight()
                    || y + entity.getBbHeight() > level.getMaxBuildHeight()) continue;
            BlockPos position = BlockPos.containing(x, y, z);
            if (!level.hasChunkAt(position)
                    || !level.getWorldBorder().isWithinBounds(position)) continue;
            AABB destination = entity.getBoundingBox().move(
                    x - fromX, y - fromY, z - fromZ);
            if (!level.noCollision(entity, destination)) continue;

            if (entity instanceof ServerPlayer player)
                player.connection.teleport(x, y, z, player.getYRot(), player.getXRot());
            else
                entity.teleportTo(x, y, z);
            entity.fallDistance = 0;
            return SpellCastResult.SUCCESS;
        }
        return SpellCastResult.EFFECT_FAILED;
    }

    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster,
                                  @Nullable Entity directEntity, Level level,
                                  List<ISpellModifier> modifiers, BlockHitResult target,
                                  int index, int ticksUsed) {
        return SpellCastResult.EFFECT_FAILED;
    }
}
""")

props = checkout / "gradle.properties"
old = props.read_text(encoding="utf-8")
if old.count("mod_version=1.5.0-restored.41") != 1:
    raise RuntimeError("v0.42 requires a clean v0.41 restoration baseline")
props.write_text(old.replace("mod_version=1.5.0-restored.41",
                             "mod_version=1.5.0-restored.42", 1),
                 encoding="utf-8")
print("PASS v0.42 patch: Disarm genuine hand selection, safe drops and Blink collision-safe forward teleport")
