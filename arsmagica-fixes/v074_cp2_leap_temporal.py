#!/usr/bin/env python3
"""v0.74 CP2: original Leap and ChronoAnchor effects, harden Temporal Anchor.

AM2 1.10.2 bytecode evidence:
  Leap: BuffEffectLeap, duration 600 ticks, mana 70, AIR 0.01,
        White Rune + Hopper; DURATION and BUFF_POWER modifiers.
  ChronoAnchor: BuffEffectTemporalAnchor, duration 600 ticks, mana 80,
        ARCANE 0.15, restore X/Y/Z/yaw/pitch/head yaw/health/mana
        on expiration. Uses DURATION and BUFF_POWER modifiers.
No placeholder registry objects. No invented ritual hourglass.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2: raise SystemExit("Usage: v074_cp2_leap_temporal.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
data=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
def once(file,before,after):
    old=file.read_text(encoding="utf-8")
    if old.count(before)!=1: raise RuntimeError(f"v0.74 source drift: {file} ({old.count(before)}) {before[:110]!r}")
    file.write_text(old.replace(before,after,1),encoding="utf-8")

newclass=src/"common/spell/component/EclipseOriginalTimedBuff.java"
if newclass.exists():raise RuntimeError("Timed Buff class already exists")
newclass.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.SpellPartStats;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import org.jetbrains.annotations.Nullable;
import java.util.List;
import java.util.function.Supplier;

/**
 * Original AM2 1.10.2 Leap/ChronoAnchor share a 600-tick base duration,
 * not the generic Config.SERVER.DURATION. Both accept DURATION + BUFF_POWER.
 * Extends generic component machinery without registering placeholder effects.
 */
public final class EclipseOriginalTimedBuff extends AbstractComponent {
    private final Supplier<? extends MobEffect> effect;

    public EclipseOriginalTimedBuff(Supplier<? extends MobEffect> effect) {
        super(SpellPartStats.DURATION,SpellPartStats.POWER);
        this.effect=effect;
    }

    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,
          @Nullable Entity directEntity,Level level,List<ISpellModifier> modifiers,
          EntityHitResult target,int index,int ticksUsed) {
        if(!(target.getEntity() instanceof LivingEntity victim))
            return SpellCastResult.EFFECT_FAILED;
        if(level.isClientSide()) return SpellCastResult.SUCCESS;
        var helper=ArsMagicaAPI.get().getSpellHelper();
        float length=helper.getModifiedStat(600f,SpellPartStats.DURATION,
                modifiers,spell,caster,target,index);
        float strength=helper.getModifiedStat(0f,SpellPartStats.POWER,
                modifiers,spell,caster,target,index);
        if(!Float.isFinite(length)||!Float.isFinite(strength)||length<=0)
            return SpellCastResult.EFFECT_FAILED;
        int ticks=Math.max(1,Math.min(20*60*60*6,Math.round(length)));
        int amplifier=Math.max(0,Math.min(20,(int)strength));
        return victim.addEffect(new MobEffectInstance(effect.get(),ticks,amplifier))
                ? SpellCastResult.SUCCESS:SpellCastResult.EFFECT_FAILED;
    }

    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,
          @Nullable Entity directEntity,Level level,List<ISpellModifier> modifiers,
          BlockHitResult target,int index,int ticksUsed) {
        return SpellCastResult.EFFECT_FAILED;
    }
}
""",encoding="utf-8")
parts=src/"common/init/AMSpellParts.java"
once(parts,
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EnderIntervention;",
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EnderIntervention;\nimport com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalTimedBuff;")
once(parts,
'    RegistryObject<Effect>             JUMP_BOOST          = SPELL_PARTS.register("jump_boost",          () -> new Effect(MobEffects.JUMP));',
'    RegistryObject<EclipseOriginalTimedBuff> JUMP_BOOST     = SPELL_PARTS.register("jump_boost",          () -> new EclipseOriginalTimedBuff(() -> MobEffects.JUMP));')
once(parts,
'    RegistryObject<Effect>             TEMPORAL_ANCHOR     = SPELL_PARTS.register("temporal_anchor",     () -> new Effect(AMMobEffects.TEMPORAL_ANCHOR));',
'    RegistryObject<EclipseOriginalTimedBuff> TEMPORAL_ANCHOR = SPELL_PARTS.register("temporal_anchor", () -> new EclipseOriginalTimedBuff(AMMobEffects.TEMPORAL_ANCHOR));')

temporal=src/"common/effect/TemporalAnchorEffect.java"
once(temporal,
"""        entity.getPersistentData().put(ArsMagicaAPI.MOD_ID, new CompoundTag());
        entity.getPersistentData().getCompound(ArsMagicaAPI.MOD_ID).put("TemporalAnchor", tag);""",
"""        // EffectHandler calls startEffect again after entity reload. Never
        // replace the original snapshot with its halfway-through position.
        if (!hasSnapshot(entity)) {
            CompoundTag saved=entity.getPersistentData().getCompound(ArsMagicaAPI.MOD_ID);
            saved.put("TemporalAnchor",tag);
            entity.getPersistentData().put(ArsMagicaAPI.MOD_ID,saved);
        }""")
once(temporal,
"""    @Override
    public void stopEffect(LivingEntity entity, MobEffectInstance effect) {
        var api = ArsMagicaAPI.get();
        CompoundTag tag = entity.getPersistentData().getCompound(ArsMagicaAPI.MOD_ID).getCompound("TemporalAnchor");
        entity.setPos(tag.getDouble("X"), tag.getDouble("Y"), tag.getDouble("Z"));
        entity.setXRot(tag.getFloat("RotationPitch"));
        entity.setYRot(tag.getFloat("RotationYaw"));
        entity.setYHeadRot(tag.getFloat("RotationYawHead"));
        api.getManaHelper().setMana(entity, tag.getFloat("Mana"));
        api.getBurnoutHelper().setBurnout(entity, tag.getFloat("Burnout"));
        entity.setHealth(tag.getFloat("Health"));
    }""",
"""    /** The original buff persists its snapshot until the effect expires.
     * Never revive/teleport using an uninitialized empty tag.
     */
    public static boolean hasSnapshot(LivingEntity entity) {
        var outer=entity.getPersistentData().getCompound(ArsMagicaAPI.MOD_ID);
        if(!outer.contains("TemporalAnchor",10)) return false;
        CompoundTag tag=outer.getCompound("TemporalAnchor");
        return tag.contains("X",99)&&tag.contains("Y",99)&&tag.contains("Z",99)
                && tag.contains("Health",99)&&tag.contains("Mana",99);
    }

    @Override
    public void stopEffect(LivingEntity entity,MobEffectInstance effect) {
        if(entity.level().isClientSide() || !hasSnapshot(entity)) return;
        CompoundTag outer=entity.getPersistentData().getCompound(ArsMagicaAPI.MOD_ID);
        CompoundTag tag=outer.getCompound("TemporalAnchor");
        double x=tag.getDouble("X"),y=tag.getDouble("Y"),z=tag.getDouble("Z");
        if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z)) {
            outer.remove("TemporalAnchor");
            entity.getPersistentData().put(ArsMagicaAPI.MOD_ID,outer);
            return;
        }
        net.minecraft.core.BlockPos destination=net.minecraft.core.BlockPos.containing(x,y,z);
        var level=entity.level();
        if(!level.getWorldBorder().isWithinBounds(destination)
                || y < level.getMinBuildHeight()
                || y+entity.getBbHeight()>level.getMaxBuildHeight()
                || !level.hasChunkAt(destination)
                || !level.hasChunkAt(destination.above())
                || level.getFluidState(destination).is(net.minecraft.tags.FluidTags.LAVA)
                || !level.noCollision(entity,entity.getBoundingBox().move(
                    x-entity.getX(),y-entity.getY(),z-entity.getZ())))
            { // Refuse invalid destination; permit a fresh legitimate anchor later.
                outer.remove("TemporalAnchor");
                entity.getPersistentData().put(ArsMagicaAPI.MOD_ID,outer);
                return;
            }
        // Consume before the teleport to prevent repeated effects/duplication.
        outer.remove("TemporalAnchor");
        entity.getPersistentData().put(ArsMagicaAPI.MOD_ID,outer);
        if(entity instanceof net.minecraft.server.level.ServerPlayer player)
            player.connection.teleport(x,y,z,tag.getFloat("RotationYaw"),tag.getFloat("RotationPitch"));
        else entity.teleportTo(x,y,z);
        entity.setYHeadRot(tag.getFloat("RotationYawHead"));
        var api=ArsMagicaAPI.get();
        api.getManaHelper().setMana(entity,tag.getFloat("Mana"));
        // Keep burnout restoration in the modern port, though not the legacy buff.
        if(tag.contains("Burnout",99)) api.getBurnoutHelper().setBurnout(entity,tag.getFloat("Burnout"));
        entity.setHealth(Math.min(entity.getMaxHealth(),Math.max(1f,tag.getFloat("Health"))));
        entity.fallDistance=0;
    }""")
handler=src/"common/handler/EffectHandler.java"
once(handler,
"""        if (entity.hasEffect(AMMobEffects.TEMPORAL_ANCHOR.get())) {
            entity.removeEffect(AMMobEffects.TEMPORAL_ANCHOR.get());
            event.setCanceled(true);
        }""",
"""        if (entity.hasEffect(AMMobEffects.TEMPORAL_ANCHOR.get())
                && com.github.minecraftschurlimods.arsmagicalegacy.common.effect.TemporalAnchorEffect
                    .hasSnapshot(entity)) {
            entity.removeEffect(AMMobEffects.TEMPORAL_ANCHOR.get());
            // Only cancel death if the snapshot succeeded in restoring life.
            if(entity.getHealth()>0f) event.setCanceled(true);
        }""")
# EffectHandler MAGIC_SHIELD registered effect has zero-based amplifiers.
# Dividing by amplifier 0 caused infinity damage and server instability.
once(handler,
"""            event.setAmount(event.getAmount() / (float) Objects.requireNonNull(entity.getEffect(AMMobEffects.MAGIC_SHIELD.get())).getAmplifier());""",
"""            int power=Objects.requireNonNull(entity.getEffect(AMMobEffects.MAGIC_SHIELD.get())).getAmplifier();
            event.setAmount(event.getAmount()/(float)(power+1));""")
leap=data/"jump_boost.json"
if not leap.exists():raise RuntimeError("Missing existing Jump Boost recipe")
l=json.loads(leap.read_text(encoding="utf-8"))
l["manaCost"]=70.0
l["affinities"]={"arsmagicalegacy:air":0.01}
l["recipe"]=[
  {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":"arsmagicalegacy:white_rune"}},
  {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":"minecraft:hopper"}}]
leap.write_text(json.dumps(l,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
anchor=data/"temporal_anchor.json"
if not anchor.exists():raise RuntimeError("Missing existing Temporal Anchor recipe")
t=json.loads(anchor.read_text(encoding="utf-8"))
t["manaCost"]=80.0
t["affinities"]={"arsmagicalegacy:arcane":0.15}
# The legacy recipe's two SRG-named vanilla items need verified mappings;
# preserve their existing modern ingredient references rather than fabricate.
anchor.write_text(json.dumps(t,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties"
p=props.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.73")!=1:raise RuntimeError("v0.74 expects stacked v0.73")
props.write_text(p.replace("mod_version=1.5.0-restored.73","mod_version=1.5.0-restored.74"),encoding="utf-8")
print("PASS v0.74 CP2: original 600-tick Leap/Chrono buff, 70/80 mana, original Leap altar ingredients, safe temporal restore, shield divide-by-zero fix")
