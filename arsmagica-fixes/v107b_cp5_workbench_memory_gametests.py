#!/usr/bin/env python3
"""CP5 v1.07 four in-world Forge GameTests for real recipe-memory locking."""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v107b_cp5_recipe_lock_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP5WorkbenchMemoryGameTests.java"
if path.exists():raise RuntimeError("Duplicate CP5 Workbench recipe memory GameTests")
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP5WorkbenchMemoryGameTests {
    private static final BlockPos BENCH=new BlockPos(1,2,1);
    private static EclipseMagiciansWorkbenchBlockEntity machine(GameTestHelper h){
        h.setBlock(BENCH,AMBlocks.MAGICIANS_WORKBENCH.get());
        var be=h.getLevel().getBlockEntity(h.absolutePos(BENCH));
        if(!(be instanceof EclipseMagiciansWorkbenchBlockEntity bench))
            throw new AssertionError("No real Workbench for recipe-memory GameTest");
        return bench;
    }
    private static void makeSticksIngredients(EclipseMagiciansWorkbenchBlockEntity machine){
        machine.setItem(0,new ItemStack(Items.OAK_PLANKS));
        machine.setItem(3,new ItemStack(Items.OAK_PLANKS));
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench_memory")
    public static void emptyRecipeMemoryRejectsLockButton(GameTestHelper h){
        var bench=machine(h);
        Player player=h.makeMockPlayer();
        var menu=new EclipseMagiciansWorkbenchMenu(12,player.getInventory(),bench);
        if(menu.clickMenuButton(player,3)||bench.isRecipeLocked(0)
           ||!bench.getRememberedOutputs().isEmpty()){
            h.fail("Workbench accepted a lock on nonexistent recipe");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench_memory")
    public static void craftAndLockRecipeViaServerMenuButton(GameTestHelper h){
        var bench=machine(h);
        Player player=h.makeMockPlayer();
        makeSticksIngredients(bench);
        if(!bench.craft(player,0)){
            h.fail("Could not create real remembered sticks recipe");return;
        }
        var menu=new EclipseMagiciansWorkbenchMenu(12,player.getInventory(),bench);
        if(!menu.clickMenuButton(player,3)||!bench.isRecipeLocked(0)
           ||bench.getRememberedOutputs().get(0).getItem()!=Items.STICK){
            h.fail("Server GUI button did not lock the latest real recipe");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench_memory")
    public static void lockedRecipeSurvivesRepeatedCraft(GameTestHelper h){
        var bench=machine(h);
        Player player=h.makeMockPlayer();
        makeSticksIngredients(bench);
        if(!bench.craft(player,0)){
            h.fail("Could not create remembered recipe");return;
        }
        bench.toggleRecipeLocked(0);
        makeSticksIngredients(bench);
        if(!bench.craft(player,0)||!bench.isRecipeLocked(0)
           ||bench.getRememberedOutputs().size()!=1
           ||bench.getItem(18).getCount()!=8){
            h.fail("Crafting the same output deleted or duplicated a locked recipe");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench_memory")
    public static void lockedRecipeFlagSurvivesWorldSaveAndUnlock(GameTestHelper h){
        var bench=machine(h);
        Player player=h.makeMockPlayer();
        makeSticksIngredients(bench);
        if(!bench.craft(player,0)){
            h.fail("Real recipe did not craft");return;
        }
        bench.toggleRecipeLocked(0);
        var saved=bench.saveWithFullMetadata();
        var restored=new EclipseMagiciansWorkbenchBlockEntity(
            h.absolutePos(BENCH),h.getLevel().getBlockState(h.absolutePos(BENCH)));
        restored.load(saved);
        if(!restored.isRecipeLocked(0)){
            h.fail("Workbench lock bit lost from world NBT");return;
        }
        restored.toggleRecipeLocked(0);
        if(restored.isRecipeLocked(0)){
            h.fail("Saved recipe can no longer be unlocked");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP5 v1.07 four Forge GameTests: empty memory rejection, menu lock button, locked repeat-crafting, save/reload/unlock")
