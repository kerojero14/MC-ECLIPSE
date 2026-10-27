#!/usr/bin/env python3
"""CP6 v1.25 three Forge GameTests for persisted Jar slot and malformed NBT.
Prepared as Java tests; not yet run on Forge/Java17.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v125_cp6_persistence_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6FlickerPersistenceGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP6 duplicate persistence tests")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP6FlickerPersistenceGameTests {
    private static final BlockPos ORIGIN=new BlockPos(2,2,2);
    private static FlickerHabitatBlockEntity place(GameTestHelper h){
        h.setBlock(ORIGIN,AMBlocks.FLICKER_HABITAT.get());
        return (FlickerHabitatBlockEntity)h.getBlockEntity(ORIGIN);
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_persistence")
    public static void badSizeCannotCreateAdditionalHabitatSlots(GameTestHelper h){
        var be=place(h);
        CompoundTag root=be.saveWithFullMetadata();
        CompoundTag slot=root.getCompound("eclipse_flicker_single_slot");
        slot.putInt("Size",900);
        root.put("eclipse_flicker_single_slot",slot);
        be.load(root);
        if(be.getOriginalOperatorSlot().getSlots()!=1){
            h.fail("Malformed NBT changed the fixed historical one-slot Habitat");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_persistence")
    public static void oldJarAffinitySurvivesRestrictedNbtLoad(GameTestHelper h){
        var be=place(h);
        ItemStack jar=EclipseFlickerJarItem.filled(AMItems.ECLIPSE_FLICKER_JAR.get(),"water");
        be.getOriginalOperatorSlot().insertItem(0,jar,false);
        CompoundTag root=be.saveWithFullMetadata();
        CompoundTag slot=root.getCompound("eclipse_flicker_single_slot");
        slot.putInt("Size",0);
        root.put("eclipse_flicker_single_slot",slot);
        be.load(root);
        if(be.getOriginalOperatorSlot().getSlots()!=1 ||
           !"water".equals(EclipseFlickerJarItem.affinity(
             be.getOriginalOperatorSlot().getStackInSlot(0)))){
            h.fail("One-slot migration lost a valid captured Jar or trusted hostile Size");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_persistence")
    public static void extraNbtSlotCannotInjectFreeItem(GameTestHelper h){
        var be=place(h);
        CompoundTag root=be.saveWithFullMetadata();
        CompoundTag inventory=new CompoundTag();
        inventory.putInt("Size",128);
        ListTag items=new ListTag();
        ItemStack jar=EclipseFlickerJarItem.filled(AMItems.ECLIPSE_FLICKER_JAR.get(),"ender");
        CompoundTag illegal=jar.save(new CompoundTag());
        illegal.putByte("Slot",(byte)17);
        items.add(illegal);
        inventory.put("Items",items);
        root.put("eclipse_flicker_single_slot",inventory);
        be.load(root);
        if(be.getOriginalOperatorSlot().getSlots()!=1 ||
          !be.getOriginalOperatorSlot().getStackInSlot(0).isEmpty()){
            h.fail("Invalid Slot=17 injected a free Jar into the historical slot");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";v=p.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.124")!=1:raise RuntimeError("v1.25 follows v1.24")
p.write_text(v.replace("mod_version=1.5.0-restored.124",
    "mod_version=1.5.0-restored.125"),encoding="utf-8")
print("CP6 v1.25: three Forge GameTests staged for one-slot NBT integrity; unexecuted")
