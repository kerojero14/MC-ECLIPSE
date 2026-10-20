#!/usr/bin/env python3
"""Ars Magica 2 v0.40 – complete playable phylactery -> altar -> Summon path.

Source of behavior: AM2 1.10.2 Summon.summonCreature, Summon.getSummonType,
SpellValidator and ItemCrystalPhylactery.  This is an adaptation to the
Forge 1.20.1 registries and AI, not a claim of 1:1 mob faction behavior.
This patch changes only the temporary upstream checkout in GitHub Actions.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 arsmagica-fixes/v040_original_summon.py arsmagica-upstream")
checkout = Path(sys.argv[1])
base = checkout / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def replace(path, before, after):
    text = path.read_text(encoding="utf-8")
    count = text.count(before)
    if count != 1:
        raise RuntimeError(f"v0.40 expected exactly one source anchor, got {count}: {path}: {before[:110]!r}")
    path.write_text(text.replace(before, after, 1), encoding="utf-8")

def new_java(path, code):
    target = base / path
    if target.exists() and target.read_text(encoding="utf-8") != code:
        raise RuntimeError("Refusing to overwrite upstream class: " + str(target))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(code, encoding="utf-8")

# Dedicated summon lifecycle manager: player-owned faction, timed despawn,
# per-caster cap and no damage to the summoner. Stored in entity persistent NBT
# so unloading/reloading a chunk does not reset the original 4800-tick life.
new_java("common/spell/EclipseOriginalSummonManager.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.spell;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.AbstractBoss;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.LivingEvent;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.List;
import java.util.UUID;

/** Server-authoritative AM2 summon ownership / duration. */
public final class EclipseOriginalSummonManager {
    public static final String OWNER_KEY = "arsmagicalegacy:summon_owner";
    public static final String EXPIRES_KEY = "arsmagicalegacy:summon_expires";
    private static final int MAX_SUMMONS = 3;

    private EclipseOriginalSummonManager() {}

    public static boolean summon(ServerLevel server, LivingEntity caster,
                                 EntityType<?> type, Vec3 position, int duration) {
        if (type == EntityType.ENDER_DRAGON || type == EntityType.WITHER ||
            type == EntityType.WARDEN || caster.level() != server) return false;
        long active = server.getEntitiesOfClass(Mob.class,
                caster.getBoundingBox().inflate(128),
                entity -> entity.isAlive() && entity.getPersistentData().hasUUID(OWNER_KEY)
                        && caster.getUUID().equals(entity.getPersistentData().getUUID(OWNER_KEY))).size();
        if (active >= MAX_SUMMONS) return false;

        Entity created = type.create(server);
        if (!(created instanceof Mob mob) || mob instanceof AbstractBoss) return false;
        boolean valid = false;
        // Do not overwrite solid blocks or spawn entities inside an existing mob.
        for (int attempt = 0; attempt < 8; attempt++) {
            Vec3 at = attempt == 0 ? position : position.add(
                    (server.random.nextDouble() - 0.5d) * 3.0d,
                    attempt % 2, (server.random.nextDouble() - 0.5d) * 3.0d);
            mob.moveTo(at.x, at.y, at.z, caster.getYRot(), 0);
            BlockPos feet = mob.blockPosition();
            if (server.hasChunkAt(feet) && server.noCollision(mob, mob.getBoundingBox())) {
                valid = true;
                break;
            }
        }
        if (!valid) return false;

        mob.getPersistentData().putUUID(OWNER_KEY, caster.getUUID());
        mob.getPersistentData().putLong(EXPIRES_KEY,
                server.getGameTime() + Math.max(20, Math.min(24000, duration)));
        mob.setPersistenceRequired();
        if (mob instanceof Monster) mob.setTarget(null);
        return server.addFreshEntity(mob);
    }

    public static void onLivingTick(LivingEvent.LivingTickEvent event) {
        if (!(event.getEntity() instanceof Mob mob) ||
                !(mob.level() instanceof ServerLevel level) ||
                !mob.getPersistentData().hasUUID(OWNER_KEY)) return;

        if (level.getGameTime() >= mob.getPersistentData().getLong(EXPIRES_KEY)) {
            mob.discard();
            return;
        }
        UUID ownerId = mob.getPersistentData().getUUID(OWNER_KEY);
        Entity ownerEntity = level.getEntity(ownerId);
        if (!(ownerEntity instanceof LivingEntity owner) || !owner.isAlive()) return;
        if (mob.getTarget() == owner) mob.setTarget(null);
        // AM2 faction allegiance: do not acquire or attack the summoner.
        if (level.getGameTime() % 20 != 0) return;
        if (mob.distanceToSqr(owner) > 100d)
            mob.getNavigation().moveTo(owner, 1.15d);
        if (mob instanceof Monster && mob.getTarget() == null) {
            List<Monster> enemies = level.getEntitiesOfClass(Monster.class,
                    new AABB(owner.blockPosition()).inflate(12),
                    e -> e != mob && e.isAlive() &&
                            !e.getPersistentData().hasUUID(OWNER_KEY));
            if (!enemies.isEmpty()) {
                Monster nearest = enemies.get(0);
                double distance = nearest.distanceToSqr(owner);
                for (Monster enemy : enemies) {
                    double candidate = enemy.distanceToSqr(owner);
                    if (candidate < distance) {
                        nearest = enemy;
                        distance = candidate;
                    }
                }
                mob.setTarget(nearest);
            }
        }
    }

    public static void onLivingAttack(LivingAttackEvent event) {
        Entity attacker = event.getSource().getEntity();
        if (attacker instanceof Mob mob && mob.getPersistentData().hasUUID(OWNER_KEY)
                && event.getEntity().getUUID().equals(
                mob.getPersistentData().getUUID(OWNER_KEY))) {
            event.setCanceled(true);
        }
    }
}
""")

# Original Summon was a COMPLETE no-op in the 1.20.1 base. Summon now picks
# the phylactery's mob type from the completed spell; default: skeleton.
summon = base / "common/spell/component/Summon.java"
before = summon.read_text(encoding="utf-8")
if "return SpellCastResult.EFFECT_FAILED;" not in before or before.count("return SpellCastResult.EFFECT_FAILED;") != 2:
    raise RuntimeError("Summon is not the expected two-stub upstream class")
summon.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EclipseOriginalSummonManager;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.SpellPartStats;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Original AM2 duration-based Summon, including phylactery-selected type. */
public class Summon extends AbstractComponent {
    public static final String SUMMON_TYPE_KEY = "arsmagicalegacy:summon_type";

    public Summon() {
        super(SpellPartStats.DURATION);
    }

    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster, @Nullable Entity directEntity,
                                  Level level, List<ISpellModifier> modifiers,
                                  EntityHitResult target, int index, int ticksUsed) {
        return summon(spell, caster, level, modifiers,
                target.getLocation().add(0, 0.2d, 0), target, index);
    }

    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster, @Nullable Entity directEntity,
                                  Level level, List<ISpellModifier> modifiers,
                                  BlockHitResult target, int index, int ticksUsed) {
        return summon(spell, caster, level, modifiers,
                Vec3.atBottomCenterOf(target.getBlockPos().relative(target.getDirection())),
                target, index);
    }

    private static SpellCastResult summon(ISpell spell, LivingEntity caster, Level level,
                                          List<ISpellModifier> modifiers, Vec3 position,
                                          HitResult hit, int index) {
        if (level.isClientSide()) return SpellCastResult.SUCCESS;
        if (!(level instanceof ServerLevel server)) return SpellCastResult.EFFECT_FAILED;
        String chosen = spell.additionalData().getString(SUMMON_TYPE_KEY);
        // Skeleton is the original default when no phylactery was attached.
        if (chosen.isBlank()) chosen = "minecraft:skeleton";
        ResourceLocation key = ResourceLocation.tryParse(chosen);
        if (key == null || !BuiltInRegistries.ENTITY_TYPE.containsKey(key))
            return SpellCastResult.EFFECT_FAILED;
        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.get(key);
        float durationValue = ArsMagicaAPI.get().getSpellHelper().getModifiedStat(
                4800, SpellPartStats.DURATION, modifiers, spell, caster, hit, index);
        int duration = Float.isFinite(durationValue) ?
                Math.max(20, Math.min(24000, (int) durationValue)) : 4800;
        return EclipseOriginalSummonManager.summon(server, caster, type, position, duration)
                ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;
    }
}
""", encoding="utf-8")

# Register summon lifecycle on Forge event bus. Events happen only on server.
events = base / "common/handler/EventHandler.java"
replace(events,
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.SpellDataManager;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EclipseOriginalSummonManager;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.SpellDataManager;")
replace(events,
    "        forgeBus.addListener(EventHandler::rightClickBlock);",
    "        forgeBus.addListener(EventHandler::rightClickBlock);\n"
    "        forgeBus.addListener(EclipseOriginalSummonManager::onLivingTick);\n"
    "        forgeBus.addListener(EclipseOriginalSummonManager::onLivingAttack);")

# Capture exact creature ID before the consuming altar shrinks the Phylactery.
phylactery_ingredient = base / "common/spell/PhylacterySpellIngredient.java"
replace(phylactery_ingredient,
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.AltarCoreBlockEntity;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;")
replace(phylactery_ingredient,
    "            stack.shrink(amount);",
    "            if (full && level.getBlockEntity(pos) instanceof AltarCoreBlockEntity altar)\n"
    "                altar.captureSummonPhylactery(stack);\n"
    "            stack.shrink(amount);")

altar = base / "common/block/altar/AltarCoreBlockEntity.java"
replace(altar,
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.item.CrystalPhylacteryItem;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.Summon;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;")
replace(altar,
    "    private boolean isCrafting;",
    "    private boolean isCrafting;\n"
    "    public static final String SUMMON_TYPE_ALTA_KEY = \"arsmagicalegacy:altar_summon_type\";\n"
    "    private String summonType = \"\";")
replace(altar,
    "    public void load(CompoundTag pTag) {",
    "    public void load(CompoundTag pTag) {\n"
    "        summonType = pTag.getString(SUMMON_TYPE_ALTA_KEY);")
replace(altar,
    "        tag.put(RECIPE_KEY,",
    "        tag.putString(SUMMON_TYPE_ALTA_KEY, summonType);\n"
    "        tag.put(RECIPE_KEY,")
replace(altar,
    "                this.recipe = new ArrayDeque<>(spell.recipe());",
    "                if (!isCrafting) summonType = \"\";\n"
    "                this.recipe = new ArrayDeque<>(spell.recipe());")
replace(altar,
    "        helper.setSpell(stack, helper.getSpell(getBook()));",
    "        ISpell spell = helper.getSpell(getBook());\n"
    "        if (!summonType.isEmpty() && spell.parts().stream()\n"
    "                .anyMatch(part -> part instanceof Summon)) {\n"
    "            CompoundTag metadata = spell.additionalData().copy();\n"
    "            metadata.putString(Summon.SUMMON_TYPE_KEY, summonType);\n"
    "            spell = ArsMagicaAPI.get().makeSpell(spell.shapeGroups(), spell.spellStack(), metadata);\n"
    "        }\n"
    "        helper.setSpell(stack, spell);")
replace(altar,
    "    private void finishRecipe() {",
    "    /** Original AM2: a full catalyst determines which entity the spell summons. */\n"
    "    public void captureSummonPhylactery(ItemStack catalyst) {\n"
    "        if (!isCrafting || !CrystalPhylacteryItem.isFull(catalyst)) return;\n"
    "        String id = catalyst.getTag().getString(CrystalPhylacteryItem.TYPE);\n"
    "        if (!id.isBlank()) {\n"
    "            summonType = id;\n"
    "            setChanged();\n"
    "        }\n"
    "    }\n\n"
    "    private void finishRecipe() {")

# Original SpellValidator's meaningful stage restrictions: no principum
# shape after another shape, no terminus before end, and Summon MUST be
# the final component. The old port only checked the first part of each group.
spell = base / "common/spell/Spell.java"
replace(spell,
    "        //check shape groups themselves\n"
    "        for (ShapeGroup group : groups) {\n"
    "            if (group.parts().get(0).getType() != ISpellPart.SpellPartType.SHAPE) return false;\n"
    "        }\n"
    "        return true;",
    "        // AM2 SpellValidator: principum/terminus placement in every group.\n"
    "        for (ShapeGroup group : groups) {\n"
    "            if (group.parts().isEmpty() ||\n"
    "                    group.parts().get(0).getType() != ISpellPart.SpellPartType.SHAPE)\n"
    "                return false;\n"
    "            var shapes = group.shapesWithModifiers();\n"
    "            if (shapes.isEmpty()) return false;\n"
    "            for (int i = 0; i < shapes.size(); i++) {\n"
    "                var shape = shapes.get(i).getFirst();\n"
    "                if (i == 0 && shape.needsPrecedingShape()) return false;\n"
    "                if (i > 0 && shape.needsToComeFirst()) return false;\n"
    "                if (i != shapes.size() - 1 && shape.isEndShape()) return false;\n"
    "            }\n"
    "        }\n"
    "        // Original SpellValidator reserves Summon for the final stage.\n"
    "        var components = spellStack().parts().stream()\n"
    "                .filter(part -> part.getType() == ISpellPart.SpellPartType.COMPONENT)\n"
    "                .toList();\n"
    "        for (int i = 0; i < components.size() - 1; i++) {\n"
    "            if (components.get(i) instanceof\n"
    "                    com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.Summon)\n"
    "                return false;\n"
    "        }\n"
    "        return true;")

properties = checkout / "gradle.properties"
replace(properties, "mod_version=1.5.0-restored.39.1",
        "mod_version=1.5.0-restored.40")
print("PASS v0.40: Original Phylactery -> Altar -> Summon, timed minions and stage validation integrated")
