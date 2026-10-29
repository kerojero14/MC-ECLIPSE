#!/usr/bin/env python3
"""CP11 v2.07: 3 additional Forge GameTests for real Guardian Soulbound
reward item whitelist, tag requirements and divided armor XP progression.
Test methods defined, NOT run.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v207_cp11_guardian_soulbound_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP11GuardianSoulboundGameTests.java"
if p.exists():raise RuntimeError("CP11 Soulbound GameTest duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorExperienceEvents;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseGuardianSoulboundEvents;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP11GuardianSoulboundGameTests {
    @GameTest(template="empty",batch="eclipse_cp11_soulbound")
    public static void originalNineGuardianRelicsCanBeSoulbound(GameTestHelper h){
        var relics=java.util.List.of(
            AMItems.ARCANE_GUARDIAN_SPELLBOOK.get(),
            AMItems.EARTH_ARMOR.get(),AMItems.ENDER_BOOTS.get(),
            AMItems.FIRE_EARS.get(),AMItems.WINTER_ARM.get(),
            AMItems.LIFE_WARD.get(),AMItems.LIGHTNING_CHARM.get(),
            AMItems.NATURE_SCYTHE.get(),AMItems.WATER_ORBS.get());
        if(relics.size()!=9){
            h.fail("Original source requires nine real rare Guardian rewards");
            return;
        }
        for(var relic:relics){
            ItemStack stack=new ItemStack(relic);
            stack.getOrCreateTag().putBoolean("cp11Soulbound",true);
            if(!EclipseGuardianSoulboundEvents.isSoulbound(stack)){
                h.fail("Guardian reward not recognized as actual Soulbound relic");
                return;
            }
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp11_soulbound")
    public static void unrelatedFakeSoulboundItemNeverRetained(GameTestHelper h){
        ItemStack diamond=new ItemStack(Items.DIAMOND);
        diamond.getOrCreateTag().putBoolean("cp11Soulbound",true);
        if(EclipseGuardianSoulboundEvents.isSoulbound(diamond)){
            h.fail("Arbitrary NBT-marked non-AM2 item bypassed player death rules");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp11_soulbound")
    public static void armorXpSplitsAcrossFourWornPieces(GameTestHelper h){
        var player=h.makeMockPlayer();
        ItemStack helmet=new ItemStack(AMItems.FIRE_EARS.get());
        ItemStack chest=new ItemStack(AMItems.EARTH_ARMOR.get());
        ItemStack legs=new ItemStack(AMItems.WATER_ORBS.get());
        ItemStack boots=new ItemStack(AMItems.ENDER_BOOTS.get());
        player.setItemSlot(EquipmentSlot.HEAD,helmet);
        player.setItemSlot(EquipmentSlot.CHEST,chest);
        player.setItemSlot(EquipmentSlot.LEGS,legs);
        player.setItemSlot(EquipmentSlot.FEET,boots);
        EclipseArmorExperienceEvents.addArmorXp(player,100d);
        for(ItemStack stack:new ItemStack[]{helmet,chest,legs,boots}){
            if(Math.abs(EclipseArmorExperienceEvents.xp(stack)-25d)>.01d){
                h.fail("Unequal armor XP distribution/duplicate XP on damage");
                return;
            }
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.206")!=1:raise RuntimeError("CP11 v2.07 requires v2.06")
props.write_text(s.replace("mod_version=1.5.0-restored.206",
                        "mod_version=1.5.0-restored.207"),encoding="utf-8")
print("CP11 v2.07 three Soulbound/ArmorXP Forge GameTests defined, no runs; 11 CP11 tests total")
