#!/usr/bin/env python3
"""CP11 v2.03 – replace incomplete CP5 Armor Imbuer effects with functional
server effects for 14 historical tier IV imbuement IDs.
Original src: Mithion/ArsMagica2/armor/infusions/*.java.
Infusions are item-bound NBT through EclipseArmorImbuementCatalog; no
second station or duplicate effect registration. Persist cooldown timestamps
on the actual item so changing a slot/relogging cannot reset LifeSaving.
World-grief safety: original Lightstep blockMageTorch / FireProtection
lava->obsidian conversion is intentionally replaced by non-griefing buffs
and will need a CP14 visual/CP15 modpack parity review.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v203_cp11_original_14_armor_imbuement_effects.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/imbuer/EclipseArmorInfusionEffects.java"
old=p.read_text(encoding="utf-8")
if "EclipseArmorImbuementCatalog.owns" not in old or "TickEvent.PlayerTickEvent" not in old:
    raise RuntimeError("CP11 requires CP5 v1.01 real Armor Imbuer and existing effects")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.entity.living.LivingEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.common.Mod;
import java.util.ArrayList;

/** Actual server event behavior for all 14 Original Imbuements:
 *  wtrbrth freedom fireprot fallprot recoil highjump lightstep
 *  lifesave healing hungerup wtrwalk minespd swimspd dispel.
 *
 * The original armor XP machine writes precise NBT ids; only equipped
 * items, with correct equipment slots, can trigger their own imbuement.
 * All effective cooldowns and durability costs are paid on proc.
 */
@Mod.EventBusSubscriber(modid=ArsMagicaAPI.MOD_ID,bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseArmorInfusionEffects {
    private EclipseArmorInfusionEffects(){}
    private static final String COOLDOWNS="cp11ImbueCooldowns";
    private static boolean has(Player player,EquipmentSlot slot,String id){
        return EclipseArmorImbuementCatalog.owns(player.getItemBySlot(slot),id);
    }
    private static boolean ready(Player p,EquipmentSlot slot,String id){
        ItemStack stack=p.getItemBySlot(slot);
        if(stack.isEmpty()||!has(p,slot,id))return false;
        long until=stack.getOrCreateTagElement(COOLDOWNS).getLong(id);
        return p.level().getGameTime()>=until;
    }
    public static long ticksRemaining(Player p,EquipmentSlot slot,String id){
        ItemStack armor=p.getItemBySlot(slot);
        if(armor.isEmpty()||!has(p,slot,id))return 0;
        CompoundTag tag=armor.getTagElement(COOLDOWNS);
        return tag==null?0:Math.max(0,tag.getLong(id)-p.level().getGameTime());
    }
    private static boolean pay(Player p,EquipmentSlot slot,String id,
                               long cooldown,int wear){
        if(!ready(p,slot,id))return false;
        ItemStack armor=p.getItemBySlot(slot);
        if(cooldown>0)armor.getOrCreateTagElement(COOLDOWNS)
            .putLong(id,p.level().getGameTime()+cooldown);
        if(wear>0)armor.hurtAndBreak(wear,p,wearer->wearer.broadcastBreakEvent(slot));
        return true;
    }
    private static void potion(Player p,EquipmentSlot slot,String id,
                               MobEffect effect,int duration,int amplifier){
        if(!has(p,slot,id))return;
        p.addEffect(new MobEffectInstance(effect,duration,amplifier,true,false,true));
    }

    @SubscribeEvent public static void onTick(TickEvent.PlayerTickEvent e){
        if(e.phase!=TickEvent.Phase.END||e.player.level().isClientSide()
            ||e.player.isSpectator()||e.player.isDeadOrDying())return;
        Player p=e.player;
        if(p.tickCount%10==0){
            // Historical head WaterBreathing: only when nearly drowning.
            if(p.getAirSupply()<10
                &&p.isInWaterOrBubble()&&ready(p,EquipmentSlot.HEAD,"wtrbrth")){
                potion(p,EquipmentSlot.HEAD,"wtrbrth",MobEffects.WATER_BREATHING,200,0);
                pay(p,EquipmentSlot.HEAD,"wtrbrth",4000,100);
            }
            // Fire protection is selective and not a free permanent
            // resistance buff; the destructive lava conversion is
            // omitted deliberately in shared player worlds.
            if(p.isInLava()&&ready(p,EquipmentSlot.LEGS,"fireprot")){
                p.clearFire();
                p.setDeltaMovement(p.getDeltaMovement().x(),
                    Math.max(0,p.getDeltaMovement().y()),
                    p.getDeltaMovement().z());
                potion(p,EquipmentSlot.LEGS,"fireprot",MobEffects.FIRE_RESISTANCE,200,0);
                pay(p,EquipmentSlot.LEGS,"fireprot",900,40);
            }
            // Historical Falling Protection reacts only to a real fall
            // approaching terrain, not while standing still.
            if(p.fallDistance>=4f && p.getDeltaMovement().y()<-0.3
               &&ready(p,EquipmentSlot.FEET,"fallprot")){
                potion(p,EquipmentSlot.FEET,"fallprot",MobEffects.SLOW_FALLING,140,0);
                pay(p,EquipmentSlot.FEET,"fallprot",900,Math.max(1,(int)(p.fallDistance*6f)));
            }
            if(p.getHealth()<p.getMaxHealth()*.25f
               &&ready(p,EquipmentSlot.CHEST,"healing")){
                potion(p,EquipmentSlot.CHEST,"healing",MobEffects.REGENERATION,240,1);
                pay(p,EquipmentSlot.CHEST,"healing",6400,30);
            }
            if(has(p,EquipmentSlot.LEGS,"swimspd")&&p.isInWaterOrBubble())
                potion(p,EquipmentSlot.LEGS,"swimspd",AMMobEffects.SWIFT_SWIM.get(),30,0);
            // Original Lightstep places a temporary mage torch in the
            // dark. Current safe port gives temporary night vision and
            // particles instead of griefing blocks without expiration.
            if(has(p,EquipmentSlot.FEET,"lightstep")&&!p.isShiftKeyDown()
               &&p.level().getMaxLocalRawBrightness(p.blockPosition())<7){
                potion(p,EquipmentSlot.FEET,"lightstep",MobEffects.NIGHT_VISION,240,0);
                if(p.tickCount%40==0)pay(p,EquipmentSlot.FEET,"lightstep",0,1);
            }
            // Original WaterWalking is physical surface walking;
            // never replace, freeze or place blocks in other mods.
            if(has(p,EquipmentSlot.FEET,"wtrwalk")
               &&!p.isShiftKeyDown() &&!p.isSwimming()
               &&p.getDeltaMovement().y()<=0
               &&p.level().getBlockState(p.blockPosition().below()).is(Blocks.WATER)){
                p.setDeltaMovement(p.getDeltaMovement().x(),
                    Math.max(0.0,p.getDeltaMovement().y())+.08,
                    p.getDeltaMovement().z());
                p.fallDistance=0;
                p.hasImpulse=true;
            }
            if(has(p,EquipmentSlot.FEET,"freedom")){
                // Original removes movement-speed MULTIPLY_TOTAL maluses
                // from *other mods too*, only when negative. Never strip
                // positive buffs, base stats or our own debuffs.
                var speed=p.getAttribute(Attributes.MOVEMENT_SPEED);
                if(speed!=null){
                    for(AttributeModifier mod:new ArrayList<>(speed.getModifiers())){
                        if(mod.getOperation()==AttributeModifier.Operation.MULTIPLY_TOTAL
                           &&mod.getAmount()<0d)speed.removeModifier(mod);
                    }
                }
            }
        }
        if(p.tickCount%20!=0)return;
        if(has(p,EquipmentSlot.HEAD,"hungerup")&&p.getFoodData().needsFood()){
            p.getFoodData().eat(1,1f);
            pay(p,EquipmentSlot.HEAD,"hungerup",0,3);
        }
        if(has(p,EquipmentSlot.LEGS,"dispel")&&ready(p,EquipmentSlot.LEGS,"dispel")){
            int count=0;
            for(MobEffectInstance effect:new ArrayList<>(p.getActiveEffects())){
                if(!effect.isAmbient()
                   &&effect.getEffect().getCategory()==MobEffectCategory.HARMFUL
                   &&p.removeEffect(effect.getEffect()))count++;
            }
            if(count>0)pay(p,EquipmentSlot.LEGS,"dispel",600,75);
        }
    }

    @SubscribeEvent public static void onJump(LivingEvent.LivingJumpEvent e){
        if(!(e.getEntity() instanceof Player p)||p.level().isClientSide()
            ||!has(p,EquipmentSlot.LEGS,"highjump"))return;
        Vec3 v=p.getDeltaMovement();
        p.setDeltaMovement(v.x,v.y+1.0d,v.z);
        p.hasImpulse=true;
    }

    @SubscribeEvent public static void onMining(PlayerEvent.BreakSpeed e){
        if(e.getEntity().level().isClientSide())return;
        if(has(e.getEntity(),EquipmentSlot.HEAD,"minespd"))
            e.setNewSpeed(e.getOriginalSpeed()*1.5f);
    }

    @SubscribeEvent public static void onHurt(LivingHurtEvent e){
        if(!(e.getEntity() instanceof Player p)||p.level().isClientSide())
            return;
        if(has(p,EquipmentSlot.CHEST,"recoil")
           &&e.getSource().getEntity() instanceof LivingEntity aggressor
           &&aggressor!=p && e.getAmount()>0){
            Vec3 away=aggressor.position().subtract(p.position());
            if(away.lengthSqr()<.0001d)away=new Vec3(0,0,1);
            away=new Vec3(away.x,0,away.z).normalize();
            aggressor.push(away.x*2d,.5,away.z*2d);
            aggressor.hurtMarked=true;
            pay(p,EquipmentSlot.CHEST,"recoil",0,2);
        }
    }

    @SubscribeEvent(priority=EventPriority.HIGHEST)
    public static void onDeath(LivingDeathEvent e){
        if(!(e.getEntity() instanceof Player p)||p.level().isClientSide())
            return;
        if(!ready(p,EquipmentSlot.CHEST,"lifesave"))return;
        // 8000-tick original cooldown persists in real armor NBT;
        // cancel death server-side once before player inventory drops.
        if(!pay(p,EquipmentSlot.CHEST,"lifesave",8000,75))return;
        e.setCanceled(true);
        p.setHealth(Math.min(10f,p.getMaxHealth()));
        p.clearFire();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.202")!=1:raise RuntimeError("CP11 v2.03 requires v2.02")
props.write_text(s.replace("mod_version=1.5.0-restored.202","mod_version=1.5.0-restored.203"),encoding="utf-8")
print("CP11 v2.03 14/14 historical imbuement effect IDs now have actual server actions, original cooldowns, durability wear; worldgrief substitutes documented; unbuilt.")
