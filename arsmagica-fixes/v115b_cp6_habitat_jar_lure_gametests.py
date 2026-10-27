#!/usr/bin/env python3
"""CP6 v1.15: real Forge GameTests for 1-slot habitat/jar/lure integration.
Java source tests only; none are claimed as executed by this script.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v115b_cp6_habitat_jar_lure_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6HabitatJarLureGameTests.java"
if path.exists():raise RuntimeError("CP6 duplicate habitat integration GameTests")
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerLureBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseFlickerEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP6HabitatJarLureGameTests {
    private static final BlockPos POS=new BlockPos(1,2,1);
    private static FlickerHabitatBlockEntity machine(GameTestHelper h){
        h.setBlock(POS,AMBlocks.FLICKER_HABITAT.get());
        var be=h.getLevel().getBlockEntity(h.absolutePos(POS));
        if(!(be instanceof FlickerHabitatBlockEntity habitat))
            throw new AssertionError("Missing registered Flicker Habitat BlockEntity");
        return habitat;
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat")
    public static void originalMachineHasExactlyOneSlot(GameTestHelper h){
        var be=machine(h);
        var cap=be.getCapability(ForgeCapabilities.ITEM_HANDLER).orElse(null);
        if(be.getContainerSize()!=1||cap==null||cap.getSlots()!=1
           ||cap.getSlotLimit(0)!=1){
            h.fail("Historical Habitat must expose exactly one Forge item slot, max one");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat")
    public static void focusChoosesRealOperator(GameTestHelper h){
        var be=machine(h);
        ItemStack stack=new ItemStack(AMItems.FLICKER_FOCUS.get());
        stack.getOrCreateTag().putInt(FlickerFocusItem.MODE,8);
        be.setItem(0,stack);
        if(!be.hasInstalledFocus()||be.getOperatorMode()!=8
           ||be.getItem(0).getCount()!=1){
            h.fail("Installed Focus should select Gentle Rains and persist as real item");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat")
    public static void emptyHabitatRejectsUnrelatedItems(GameTestHelper h){
        var be=machine(h);
        ItemStack stone=new ItemStack(Items.STONE);
        if(be.canPlaceItem(0,stone)){
            h.fail("Habitat accepted non-Jar non-Focus item");return;
        }
        var handler=be.getCapability(ForgeCapabilities.ITEM_HANDLER).orElse(null);
        if(handler==null||handler.insertItem(0,stone,false).isEmpty()
           ||!handler.getStackInSlot(0).isEmpty()){
            h.fail("Automation inserted unrelated Minecraft stone into Habitat");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat")
    public static void extractionReturnsOneRealFocus(GameTestHelper h){
        var be=machine(h);
        be.setItem(0,new ItemStack(AMItems.FLICKER_FOCUS.get()));
        ItemStack returned=be.extractControl();
        if(returned.getCount()!=1||returned.getItem()!=AMItems.FLICKER_FOCUS.get()
           ||!be.isEmpty()||be.hasInstalledFocus()){
            h.fail("Focus must be returned once and machine must be empty");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat")
    public static void realJarStoresCapturedAffinity(GameTestHelper h){
        ItemStack jar=new ItemStack(AMItems.FLICKER_JAR.get());
        if(EclipseFlickerJarItem.isFilled(jar)
           ||!EclipseFlickerJarItem.fill(jar,"arcane")
           ||!EclipseFlickerJarItem.isFilled(jar)
           ||!"arcane".equals(EclipseFlickerJarItem.affinity(jar))
           ||EclipseFlickerJarItem.fill(jar,"fire")){
            h.fail("Flicker Jar should fill exactly once with actual captured affinity");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat")
    public static void habitatSaveReloadRetainsRealJar(GameTestHelper h){
        var be=machine(h);
        ItemStack jar=new ItemStack(AMItems.FLICKER_JAR.get());
        if(!EclipseFlickerJarItem.fill(jar,"nature")){
            h.fail("Failed to prepare original affinity Jar");return;
        }
        be.setItem(0,jar);
        var saved=be.saveWithFullMetadata();
        var restored=new FlickerHabitatBlockEntity(
            h.absolutePos(POS),h.getLevel().getBlockState(h.absolutePos(POS)));
        restored.load(saved);
        if(restored.getContainerSize()!=1 || restored.getItem(0).getCount()!=1
           ||!"nature".equals(restored.getInstalledJarAffinity())){
            h.fail("Saved Jar affinity was lost on BlockEntity reload");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat")
    public static void registrySpawnsRealAffinityFlicker(GameTestHelper h){
        var entity=AMEntities.ECLIPSE_FLICKER.get().create(h.getLevel());
        if(!(entity instanceof EclipseFlickerEntity flicker)){
            h.fail("Missing real registered Flicker Entity");return;
        }
        flicker.setFlickerAffinity("lightning");
        if(!"lightning".equals(flicker.getFlickerAffinity())){
            h.fail("Flicker entity must retain real synced affinity");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat")
    public static void powerlessUnsignalledLureCannotSpawn(GameTestHelper h){
        h.setBlock(POS,AMBlocks.FLICKER_LURE.get());
        var be=h.getLevel().getBlockEntity(h.absolutePos(POS));
        if(!(be instanceof FlickerLureBlockEntity lure)){
            h.fail("Missing registered Lure entity");return;
        }
        int count=h.getLevel().getEntitiesOfClass(EclipseFlickerEntity.class,
            new net.minecraft.world.phys.AABB(h.absolutePos(POS)).inflate(5)).size();
        for(int i=0;i<50;i++)
            FlickerLureBlockEntity.tick(h.getLevel(),h.absolutePos(POS),lure);
        int after=h.getLevel().getEntitiesOfClass(EclipseFlickerEntity.class,
            new net.minecraft.world.phys.AABB(h.absolutePos(POS)).inflate(5)).size();
        if(after!=count){
            h.fail("Unpowered redstone-off Lure spawned a free Flicker");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("CP6 v1.15: eight source Forge GameTests installed (NOT executed)")
