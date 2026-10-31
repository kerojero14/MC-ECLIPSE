#!/usr/bin/env python3
"""CP11 v2.05: eight actual Forge GameTest methods for original
32 ability registry IDs and 14 tier-IV imbuements. DEFINED only,
not compiled/executed in this repository session.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v205_cp11_affinity_armor_regression_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP11AffinityArmorGameTests.java"
if p.exists():raise RuntimeError("CP11 GameTest duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMAbilities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorExperienceEvents;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuementCatalog;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorInfusionEffects;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseGuardianArmorItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP11AffinityArmorGameTests {

    @GameTest(template="empty",batch="eclipse_cp11")
    public static void all32HistoricalAbilityIdsRegistered(GameTestHelper h){
        long count=java.util.Arrays.stream(AMAbilities.class.getFields())
            .filter(field->field.getType()==ResourceLocation.class).count();
        if(count!=32){
            h.fail("Original affinity ability count expected 32, got "+count);
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11")
    public static void fourteenRealOriginalTierIvImbuements(GameTestHelper h){
        if(EclipseArmorImbuementCatalog.EFFECTS.size()!=14
            ||EclipseArmorImbuementCatalog.EFFECTS.stream()
                .anyMatch(e->e.tierOrdinal()!=3
                    ||EclipseArmorImbuementCatalog.requiredArmorLevel(e)!=66)){
            h.fail("Historical 14 tier-IV Armor Imbuement IDs/XP level drift");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11")
    public static void armorXpCurveRoundTripAtLevel66(GameTestHelper h){
        int value=EclipseArmorImbuementCatalog.xpAtLevel(66);
        if(value!=11097||EclipseArmorImbuementCatalog.levelAtXP(value)!=66
           ||EclipseArmorImbuementCatalog.xpAtLevel(21863)<0){
            h.fail("Original 66-level tier-IV XP curve invalid/overflow");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11")
    public static void armorImbuerConsumesRealArmorXp(GameTestHelper h){
        ItemStack helmet=new ItemStack(AMItems.FIRE_EARS.get());
        CompoundTag data=helmet.getOrCreateTagElement("AMArmorProperties");
        double start=EclipseArmorImbuementCatalog.xpAtLevel(66);
        data.putDouble("infusedXP",start);
        data.putInt("XPLevel",66);
        if(!EclipseArmorImbuementCatalog.apply(helmet,0,false)
           ||!EclipseArmorImbuementCatalog.owns(helmet,"wtrbrth")
           ||data.getDouble("infusedXP")>=start){
            h.fail("Armor Imbuer charged no XP or missing Water Breathing tag");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11")
    public static void armorImbuerRejectsWrongSlotAndDuplicate(GameTestHelper h){
        ItemStack boots=new ItemStack(AMItems.ENDER_BOOTS.get());
        if(EclipseArmorImbuementCatalog.apply(boots,7,true)){
            h.fail("Chest LifeSaving infused into boots");return;
        }
        ItemStack chest=new ItemStack(AMItems.EARTH_ARMOR.get());
        if(!EclipseArmorImbuementCatalog.apply(chest,7,true)
           ||EclipseArmorImbuementCatalog.apply(chest,7,true)){
            h.fail("Duplicate LifeSaving bypassed original armor exclusivity");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11")
    public static void armorCombatXpActuallyStoredOnWornItem(GameTestHelper h){
        var player=h.makeMockPlayer();
        ItemStack chest=new ItemStack(AMItems.EARTH_ARMOR.get());
        player.setItemSlot(EquipmentSlot.CHEST,chest);
        EclipseArmorExperienceEvents.addArmorXp(player,11097d);
        if(Math.abs(EclipseArmorExperienceEvents.xp(chest)-11097d)>.01d
           ||chest.getTagElement("AMArmorProperties").getInt("XPLevel")!=66){
            h.fail("Player combat XP not stored as real armor Imbuer NBT");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11")
    public static void lifesaveCancelsDeathAndKeepsCooldown(GameTestHelper h){
        var player=h.makeMockPlayer();
        ItemStack armor=new ItemStack(AMItems.EARTH_ARMOR.get());
        EclipseArmorImbuementCatalog.apply(armor,7,true);
        player.setItemSlot(EquipmentSlot.CHEST,armor);
        var event=new LivingDeathEvent(player,player.damageSources().generic());
        EclipseArmorInfusionEffects.onDeath(event);
        if(!event.isCanceled()||player.getHealth()<=0f
           ||EclipseArmorInfusionEffects.ticksRemaining(
                 player,EquipmentSlot.CHEST,"lifesave")!=8000){
            h.fail("Original Life Saving missing death prevention/8000 cooldown");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp11")
    public static void guardianRelicsHaveCorrectEquipmentSlots(GameTestHelper h){
        if(!(((EclipseGuardianArmorItem)AMItems.FIRE_EARS.get())
               .getEquipmentSlot(new ItemStack(AMItems.FIRE_EARS.get()))
               ==EquipmentSlot.HEAD)
          ||!(((EclipseGuardianArmorItem)AMItems.EARTH_ARMOR.get())
               .getEquipmentSlot(new ItemStack(AMItems.EARTH_ARMOR.get()))
               ==EquipmentSlot.CHEST)
          ||!(((EclipseGuardianArmorItem)AMItems.WATER_ORBS.get())
               .getEquipmentSlot(new ItemStack(AMItems.WATER_ORBS.get()))
               ==EquipmentSlot.LEGS)
          ||!(((EclipseGuardianArmorItem)AMItems.ENDER_BOOTS.get())
               .getEquipmentSlot(new ItemStack(AMItems.ENDER_BOOTS.get()))
               ==EquipmentSlot.FEET)){
            h.fail("Guardian armor historical slots drifted");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.204")!=1:raise RuntimeError("CP11 v2.05 follows v2.04")
props.write_text(s.replace("mod_version=1.5.0-restored.204","mod_version=1.5.0-restored.205"),encoding="utf-8")
print("CP11 v2.05 eight GameTests defined for 32 abilities + 14 armor effects + XP + cooldown, none executed")
