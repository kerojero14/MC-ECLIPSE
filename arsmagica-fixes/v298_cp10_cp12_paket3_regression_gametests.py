#!/usr/bin/env python3
"""Paket 3 v2.98: four additional actual Forge GameTests for CP10+CP12.

One class is deliberately in the common.entity package so the tests can
exercise the real protected Broom save/load path without reflection.
Two mage tests verify progression and NBT persistence.
All tests are DEFINED, not executed until CP15.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
 raise SystemExit("Usage: v298_cp10_cp12_paket3_regression_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity/EclipsePaket3EntityGameTests.java"
if p.exists():raise RuntimeError("Paket 3 GameTest class duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Direct tests of REAL registered mage and broom entities. */
@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipsePaket3EntityGameTests {
    private static final BlockPos B=new BlockPos(2,3,2);

    @GameTest(template="empty",batch="eclipse_paket3")
    public static void mageCanGrowFromTierOneToTwo(GameTestHelper h) {
        EclipseLightMage mage=h.spawn(AMEntities.LIGHT_MAGE.get(),B);
        if(mage.bookTier()!=0) {
            h.fail("New mage tier must start at zero");return;
        }
        mage.cp10PromoteTierFromPlayerLevel(15);
        if(mage.bookTier()!=1) {
            h.fail("Mage failed the first 15-level threshold");return;
        }
        mage.cp10PromoteTierFromPlayerLevel(30);
        mage.cp10PromoteTierFromPlayerLevel(0);
        if(mage.bookTier()!=2) {
            h.fail("Mage tier stuck at one or downgraded after player logout");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_paket3")
    public static void upgradedDarkMageTierSurvivesNBT(GameTestHelper h) {
        EclipseDarkMage mage=h.spawn(AMEntities.DARK_MAGE.get(),B);
        mage.cp10PromoteTierFromPlayerLevel(30);
        CompoundTag state=new CompoundTag();
        mage.saveWithoutId(state);
        if(state.getInt("cp10MageBookTier")!=2){
            h.fail("Upgraded mage did not save highest spell-book tier");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_paket3")
    public static void broomRejectsDuplicateSavedSlotWithoutOverwrite(GameTestHelper h) {
        EclipseMagicBroom broom=h.spawn(AMEntities.MAGIC_BROOM.get(),B);
        CompoundTag saved=new CompoundTag();
        broom.saveWithoutId(saved);
        ListTag list=new ListTag();
        CompoundTag first=new ItemStack(Items.DIAMOND,5).save(new CompoundTag());
        first.putByte("Slot",(byte)0);
        CompoundTag duplicate=new ItemStack(Items.EMERALD,10).save(new CompoundTag());
        duplicate.putByte("Slot",(byte)0);
        list.add(first);list.add(duplicate);
        saved.put("cp12BroomInventory",list);
        broom.readAdditionalSaveData(saved);
        ItemStack actual=broom.broomInventory().getItem(0);
        if(!actual.is(Items.DIAMOND)||actual.getCount()!=5){
            h.fail("Malformed duplicate NBT overwrote an already stored broom stack");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_paket3")
    public static void broomRejectsOversizedAndWrongTypeSlots(GameTestHelper h) {
        EclipseMagicBroom broom=h.spawn(AMEntities.MAGIC_BROOM.get(),B);
        CompoundTag saved=new CompoundTag();
        broom.saveWithoutId(saved);
        ListTag list=new ListTag();
        CompoundTag excessive=new ItemStack(Items.DIAMOND,100).save(new CompoundTag());
        excessive.putByte("Slot",(byte)1);
        CompoundTag malformed=new ItemStack(Items.EMERALD,2).save(new CompoundTag());
        malformed.putInt("Slot",2);
        list.add(excessive);list.add(malformed);
        saved.put("cp12BroomInventory",list);
        broom.readAdditionalSaveData(saved);
        if(!broom.broomInventory().getItem(1).isEmpty()
            ||!broom.broomInventory().getItem(2).isEmpty()){
            h.fail("Broom accepted overstacked or wrongly typed inventory NBT");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.297")!=1:
 raise RuntimeError("Paket 3 v2.98 requires v2.97")
props.write_text(v.replace("mod_version=1.5.0-restored.297",
                            "mod_version=1.5.0-restored.298",1),encoding="utf-8")
print("Paket 3: 4 Forge entity/mage regression tests defined in main Java; 0 executed")
