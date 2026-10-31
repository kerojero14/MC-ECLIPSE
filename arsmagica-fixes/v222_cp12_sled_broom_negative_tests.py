#!/usr/bin/env python3
"""CP12 v2.22 – original soulbound retrieval + no-inventory-dropping
Air Sled and 3 targeted transport negative-path Forge GameTests.

Original EntityAirSled.sneak-interact returns
ItemsCommonProxy.airSledEnchanted.copy(), always Soulbound; the original
item's deployment NBT is NOT a grant/deny flag. Preserve historical
retrieval while ensuring return occurs only once on the server.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v222_cp12_sled_broom_negative_tests.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/entity/EclipseAirSled.java"
s=p.read_text(encoding="utf-8")
old="""    private boolean isOriginalSoulbound=true;"""
new="""    // Original retrieval ALWAYS returns airSledEnchanted.
    private boolean isOriginalSoulbound=true;"""
if s.count(old)!=1:raise RuntimeError("CP12 Air Sled Soulbound field drift")
s=s.replace(old,new,1)
old="""    public void fromItemStack(ItemStack stack){
        isOriginalSoulbound=stack.hasTag()
            &&stack.getTag().getBoolean("cp11Soulbound");
    }"""
new="""    public void fromItemStack(ItemStack stack){
        // Original ItemAirSled always returns the soulbound enchanted
        // stack on recovery, even if placed via Creative with no NBT.
        isOriginalSoulbound=true;
    }"""
if s.count(old)!=1:raise RuntimeError("CP12 Air Sled Soulbound original behavior anchor moved")
p.write_text(s.replace(old,new,1),encoding="utf-8")
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12NegativeGameTests.java"
if p.exists():raise RuntimeError("CP12 negative test duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP12NegativeGameTests {
    private static final BlockPos P=new BlockPos(2,3,2);

    @GameTest(template="empty",batch="eclipse_cp12_negative")
    public static void blankCreativeAirSledStillReturnsOriginalSoulbound(GameTestHelper h){
        var sled=h.spawn(AMEntities.AIR_SLED.get(),P);
        sled.fromItemStack(new ItemStack(AMItems.AIR_SLED.get()));
        CompoundTag state=new CompoundTag();
        sled.saveWithoutId(state);
        if(!state.getBoolean("cp12Soulbound")){
            h.fail("Original AirSled retrieval must always give enchanted Soulbound sled");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_negative")
    public static void broomCannotPickUpWhenAllTenSlotsFull(GameTestHelper h){
        var broom=h.spawn(AMEntities.MAGIC_BROOM.get(),P);
        for(int i=0;i<10;i++)
            broom.broomInventory().setItem(i,new ItemStack(Items.COBBLESTONE,64));
        var drop=new ItemEntity(h.getLevel(),
            broom.getX()+.5,broom.getY(),broom.getZ(),
            new ItemStack(Items.DIAMOND,10));
        h.getLevel().addFreshEntity(drop);
        if(broom.collect(drop)||drop.isRemoved()
            ||drop.getItem().getCount()!=10){
            h.fail("Full broom inventory destroyed/duplicated foreign item stack");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_negative")
    public static void broomCannotDepositWithoutBoundLoadedChest(GameTestHelper h){
        var broom=h.spawn(AMEntities.MAGIC_BROOM.get(),P);
        broom.broomInventory().setItem(0,new ItemStack(Items.DIAMOND,4));
        if(broom.depositOnce()!=0
            ||broom.broomInventory().getItem(0).getCount()!=4){
            h.fail("Unbound broom lost items or deposited into unrelated inventory");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.221")!=1:raise RuntimeError("CP12 v2.22 requires v2.21")
props.write_text(s.replace("mod_version=1.5.0-restored.221","mod_version=1.5.0-restored.222"),encoding="utf-8")
print("CP12 v2.22 original always-Soulbound Air Sled retrieval + 3 negative Forge GameTests; 11 CP12 tests defined, none run.")
