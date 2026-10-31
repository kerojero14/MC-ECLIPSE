#!/usr/bin/env python3
"""CP6 v1.19b: negative NBT/legacy Habitat Forge in-world GameTests."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit(
    "Usage: v119b_cp6_habitat_migration_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6HabitatMigrationGameTests.java"
if p.exists():raise RuntimeError("v1.19 CP6 migrations tests already present")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP6HabitatMigrationGameTests {
    private static final BlockPos POS=new BlockPos(2,2,2);

    private static FlickerHabitatBlockEntity fresh(GameTestHelper h){
        h.setBlock(POS,AMBlocks.FLICKER_HABITAT.get());
        return (FlickerHabitatBlockEntity)h.getBlockEntity(POS);
    }
    private static FlickerHabitatBlockEntity restore(GameTestHelper h,CompoundTag data){
        var entity=new FlickerHabitatBlockEntity(
            h.absolutePos(POS),AMBlocks.FLICKER_HABITAT.get().defaultBlockState());
        entity.load(data);
        return entity;
    }

    @GameTest(template="empty",batch="eclipse_cp6_migration")
    public static void legacyWorldMissingControlTagDoesNotCrash(GameTestHelper h){
        var tile=fresh(h);
        CompoundTag nbt=tile.saveWithFullMetadata();
        nbt.remove("eclipse_flicker_control");
        var recovered=restore(h,nbt);
        int size=recovered.getCapability(ForgeCapabilities.ITEM_HANDLER)
            .map(handler->handler.getSlots()).orElse(-1);
        if(size!=1 || recovered.hasInstalledFocus()
           ||!recovered.getControlItem().isEmpty()){
            h.fail("Legacy world must restore a true empty one-slot handler");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_migration")
    public static void hostileZeroSlotHandlerSizeIsIgnored(GameTestHelper h){
        var tile=fresh(h);
        CompoundTag nbt=tile.saveWithFullMetadata();
        CompoundTag malicious=new CompoundTag();
        malicious.putInt("Size",0);
        malicious.put("Items",new ListTag());
        nbt.put("eclipse_flicker_control",malicious);
        var recovered=restore(h,nbt);
        int size=recovered.getCapability(ForgeCapabilities.ITEM_HANDLER)
            .map(handler->handler.getSlots()).orElse(-1);
        if(size!=1 ||!recovered.getControlItem().isEmpty()){
            h.fail("Corrupt zero-slot NBT resized or populated machine");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_migration")
    public static void oversizedOrWrongSlotItemsCannotDuplicate(GameTestHelper h){
        var tile=fresh(h);
        CompoundTag nbt=tile.saveWithFullMetadata();
        CompoundTag malicious=new CompoundTag();
        malicious.putInt("Size",2000);
        ItemStack jar=new ItemStack(AMItems.FLICKER_JAR.get());
        ListTag entries=new ListTag();
        CompoundTag bad=jar.save(new CompoundTag());
        bad.putInt("Slot",1);
        entries.add(bad);
        malicious.put("Items",entries);
        nbt.put("eclipse_flicker_control",malicious);
        var recovered=restore(h,nbt);
        int size=recovered.getCapability(ForgeCapabilities.ITEM_HANDLER)
            .map(handler->handler.getSlots()).orElse(-1);
        if(size!=1 ||!recovered.getControlItem().isEmpty()){
            h.fail("Hostile handler Size/Slot created an item or changed slot count");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_migration")
    public static void historicalJarAffinitySurvivesMigration(GameTestHelper h){
        var tile=fresh(h);
        ItemStack jar=new ItemStack(AMItems.FLICKER_JAR.get());
        EclipseFlickerJarItem.fill(jar,"life");
        if(!tile.insertControl(jar)){h.fail("Real jar insert failed");return;}
        var recovered=restore(h,tile.saveWithFullMetadata());
        if(!recovered.getInstalledJarAffinity().equals("life")
           ||recovered.getControlItem().getCount()!=1){
            h.fail("Captured affinity disappeared during one-slot NBT recovery");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("CP6 v1.19: four negative-world-NBT GameTests defined but not executed")
