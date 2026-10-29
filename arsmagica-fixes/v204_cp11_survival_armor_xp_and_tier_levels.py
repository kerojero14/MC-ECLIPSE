#!/usr/bin/env python3
"""CP11 v2.04: original passive Armor Imbuement XP progression.

Original ArmorEventHandler.doXPInfusion awards XP to worn armor for
taking damage and killing enemies. The CP5 Imbuer consumes historical
AMArmorProperties.infusedXP + XPLevel but CP5 has no runtime XP source,
making 66-level tier-IV items inaccessible in Survival.
This adds real server-side XP and overflow-safe XP calculation.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v204_cp11_survival_armor_xp_and_tier_levels.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/block/imbuer/EclipseArmorImbuementCatalog.java"
s=p.read_text(encoding="utf-8")
old="""    public static int xpAtLevel(int level){
        if(level<=16)return level*level+6*level;
        if(level<=31)return (int)(2.5*level*level-40.5*level+360);
        return (int)(4.5*level*level-162.5*level+2220);
    }"""
new="""    public static int xpAtLevel(int level){
        // Double arithmetic prevents 32-bit overflow in binary search.
        double v;
        if(level<=16)v=(double)level*level+6d*level;
        else if(level<=31)v=2.5d*level*level-40.5d*level+360d;
        else v=4.5d*level*level-162.5d*level+2220d;
        return v>=Integer.MAX_VALUE?Integer.MAX_VALUE:
            (int)Math.max(0,Math.floor(v));
    }"""
if s.count(old)!=1:raise RuntimeError("CP11 catalog XP curve anchor mismatch")
p.write_text(s.replace(old,new,1),encoding="utf-8")
p=src/"common/block/imbuer/EclipseArmorExperienceEvents.java"
if p.exists():raise RuntimeError("CP11 ArmorXP event duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.ArrayList;
import java.util.List;

/** Armor XP is a separate resource from player XP and mana.
 * Attacked-player damage and actual mob kills award armor XP.
 * XP is only written server-side into the existing historical tags.
 */
@Mod.EventBusSubscriber(modid=ArsMagicaAPI.MOD_ID,
    bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseArmorExperienceEvents {
    private EclipseArmorExperienceEvents(){}
    private static final EquipmentSlot[] ARMOR={
        EquipmentSlot.HEAD,EquipmentSlot.CHEST,
        EquipmentSlot.LEGS,EquipmentSlot.FEET
    };
    public static double xp(ItemStack stack){
        CompoundTag nbt=stack.getTagElement("AMArmorProperties");
        return nbt==null?0:nbt.getDouble("infusedXP");
    }
    public static void addArmorXp(Player player,double amount){
        if(player.level().isClientSide()||player.isSpectator()
            ||!Double.isFinite(amount)||amount<=0)return;
        List<ItemStack> equipment=new ArrayList<>();
        for(EquipmentSlot slot:ARMOR){
            ItemStack stack=player.getItemBySlot(slot);
            if(!stack.isEmpty()&&stack.getItem() instanceof ArmorItem)
                equipment.add(stack);
        }
        if(equipment.isEmpty())return; // no division by zero
        double perItem=amount/equipment.size();
        for(ItemStack stack:equipment){
            CompoundTag tag=stack.getOrCreateTagElement("AMArmorProperties");
            double previous=tag.getDouble("infusedXP");
            if(!Double.isFinite(previous)||previous<0)previous=0;
            double updated=Math.min(2147483647d,previous+perItem);
            tag.putDouble("infusedXP",updated);
            tag.putInt("XPLevel",EclipseArmorImbuementCatalog.levelAtXP(updated));
        }
    }
    @SubscribeEvent(priority=EventPriority.LOWEST)
    public static void onPlayerDamaged(LivingHurtEvent event){
        if(!(event.getEntity() instanceof Player player)
           ||player.level().isClientSide()||event.getAmount()<=0)return;
        if(player.isCreative())return;
        float bounded=Math.max(.05f,Math.min(5f,event.getAmount()));
        addArmorXp(player,Math.max(.01d,bounded*.15d));
    }
    @SubscribeEvent(priority=EventPriority.LOWEST)
    public static void onMobKilled(LivingDeathEvent event){
        if(!(event.getSource().getEntity() instanceof Player player)
           ||event.getEntity() instanceof Player
           ||player.level().isClientSide()||player.isCreative())return;
        LivingEntity slain=event.getEntity();
        addArmorXp(player,Math.max(1d,Math.min(20d,slain.getMaxHealth())));
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.203")!=1:raise RuntimeError("CP11 v2.04 follows v2.03")
props.write_text(s.replace("mod_version=1.5.0-restored.203","mod_version=1.5.0-restored.204"),encoding="utf-8")
print("CP11 v2.04 worn armor accrues real XP on server from hurt/kills; original level curve overflow corrected (unbuilt).")
