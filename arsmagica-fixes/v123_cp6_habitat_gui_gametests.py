#!/usr/bin/env python3
"""CP6 v1.23 – menu security, slot and no-ghost-Focus in-world checks.
Source tests only; no Forge result until a runner actually executes them.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v123_cp6_habitat_gui_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6HabitatMenuGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP6 v1.23 duplicate test")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerHabitatMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.common.util.FakePlayerFactory;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP6HabitatMenuGameTests {
    private static final BlockPos ORIGIN=new BlockPos(2,2,2);

    @GameTest(template="empty",batch="eclipse_cp6_habitat_menu")
    public static void oneHistoricalSlotAndRealPlayerInventory(GameTestHelper h){
        h.setBlock(ORIGIN,AMBlocks.FLICKER_HABITAT.get());
        var owner=(FlickerHabitatBlockEntity)h.getBlockEntity(ORIGIN);
        var player=FakePlayerFactory.getMinecraft(h.getLevel());
        var menu=new EclipseFlickerHabitatMenu(0,player.getInventory(),owner);
        if(menu.slots.size()!=37 || menu.slots.get(0).getMaxStackSize()!=1){
            h.fail("Habitat GUI must expose original one slot plus 36 inventory slots");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat_menu")
    public static void noDiamondInOriginalFlickerSlot(GameTestHelper h){
        h.setBlock(ORIGIN,AMBlocks.FLICKER_HABITAT.get());
        var owner=(FlickerHabitatBlockEntity)h.getBlockEntity(ORIGIN);
        var player=FakePlayerFactory.getMinecraft(h.getLevel());
        var menu=new EclipseFlickerHabitatMenu(0,player.getInventory(),owner);
        var result=owner.getOriginalOperatorSlot().insertItem(0,new ItemStack(Items.DIAMOND),false);
        if(result.getCount()!=1 ||!owner.getOriginalOperatorSlot().getStackInSlot(0).isEmpty()){
            h.fail("Forge GUI slot accepted invalid non-Flicker material");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_habitat_menu")
    public static void filledJarIsRealSlotInput(GameTestHelper h){
        h.setBlock(ORIGIN,AMBlocks.FLICKER_HABITAT.get());
        var owner=(FlickerHabitatBlockEntity)h.getBlockEntity(ORIGIN);
        var jar=EclipseFlickerJarItem.filled(AMItems.ECLIPSE_FLICKER_JAR.get(),"arcane");
        var rest=owner.getOriginalOperatorSlot().insertItem(0,jar,false);
        if(!rest.isEmpty() ||
           !"arcane".equals(EclipseFlickerJarItem.affinity(
               owner.getOriginalOperatorSlot().getStackInSlot(0)))){
            h.fail("Original GUI-backed Habitat rejected captured affinity Jar");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.122")!=1:raise RuntimeError("CP6 v1.23 follows v1.22")
props.write_text(s.replace("mod_version=1.5.0-restored.122",
                           "mod_version=1.5.0-restored.123"),encoding="utf-8")
print("CP6 v1.23: three additional actual Forge GameTests staged; not executed")
