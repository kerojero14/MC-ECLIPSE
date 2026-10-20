#!/usr/bin/env python3
"""v0.41: AM2 original Telekinesis pickup/XP pull, translated from 1.10.2 bytecode."""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v041_original_telekinesis.py checkout")
root=Path(sys.argv[1]); base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
path=base/"common/spell/component/Telekinesis.java"
old=path.read_text(encoding="utf-8")
if old.count("return SpellCastResult.EFFECT_FAILED;")!=2 or "class Telekinesis" not in old:
    raise RuntimeError("Original 1.20.1 Telekinesis is no longer the expected stub")
new="""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;

import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * AM2 1.10.2 Telekinesis gameplay semantics, ported to Forge 1.20.1:
 * both entity and block casts collect nearby dropped items and XP orbs
 * into a target-centred cylinder (16 horizontal / 3 vertical blocks).
 * Each pickup receives a gentle 0.15-block-per-tick inward impulse.
 * The original spell does not pick up solid blocks or push living mobs.
 */
public class Telekinesis extends AbstractComponent {
    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster,
                                  @Nullable Entity directEntity, Level level,
                                  List<ISpellModifier> modifiers, EntityHitResult target,
                                  int index, int ticksUsed) {
        return pullDrops(caster, level, target.getLocation());
    }

    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster,
                                  @Nullable Entity directEntity, Level level,
                                  List<ISpellModifier> modifiers, BlockHitResult target,
                                  int index, int ticksUsed) {
        return pullDrops(caster, level, target.getLocation());
    }

    private static SpellCastResult pullDrops(LivingEntity caster, Level level, Vec3 center) {
        if (level.isClientSide()) return SpellCastResult.SUCCESS;
        // Keep the original AM2 16x3 radius and avoid force-loading chunks.
        AABB scan = new AABB(center.x - 16, center.y - 3, center.z - 16,
                center.x + 16, center.y + 3, center.z + 16);
        List<Entity> entities = level.getEntitiesOfClass(Entity.class, scan,
                entity -> entity instanceof ItemEntity || entity instanceof ExperienceOrb);
        for (Entity entity : entities) {
            // AM2 deliberately skips very recently spawned drops.
            if (entity.tickCount < 20) continue;
            Vec3 toCenter = center.subtract(entity.position());
            if (toCenter.lengthSqr() < 0.0001d) continue;
            Vec3 direction = toCenter.normalize();
            // Original vertically rising objects are only pulled horizontally.
            if (direction.y > 0) {
                Vec3 horizontal = new Vec3(direction.x, 0, direction.z);
                if (horizontal.lengthSqr() > 0.0001d)
                    direction = horizontal.normalize();
            }
            Vec3 impulse = direction.scale(0.15d);
            entity.push(-impulse.x, -impulse.y, -impulse.z);
            // AM2 uses negative delta on direction=(item-target);
            // above direction=(target-item), so add inward impulse instead.
        }
        return SpellCastResult.SUCCESS;
    }
}
"""
# Ensure correct sign: direction is target - item, so inward push must be POSITIVE.
new=new.replace("entity.push(-impulse.x, -impulse.y, -impulse.z);",
                "entity.push(impulse.x, impulse.y, impulse.z);")
new=new.replace("""            // AM2 uses negative delta on direction=(item-target);
            // above direction=(target-item), so add inward impulse instead.
""","")
path.write_text(new, encoding="utf-8")
props=root/"gradle.properties";t=props.read_text(encoding="utf-8")
a="mod_version=1.5.0-restored.40";b="mod_version=1.5.0-restored.41"
if t.count(a)!=1:raise RuntimeError("Wrong v0.40 source baseline")
props.write_text(t.replace(a,b,1),encoding="utf-8")
print("RESTORED: Telekinesis pulls items and XP orbs exactly as AM2, with bounded 16x3 scan and 0.15 impulse")
