#!/usr/bin/env python3
"""CP5 v1.06 five extra real Forge GameTests for the adjacent-inventory flag.

Source = another REAL workbench, whose Forge capability exposes only 27
storage slots via RangedWrapper. This validates imports to/from modded
IItemHandlers without relying on vanilla Hopper sided automation quirks.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v106b_cp5_workbench_adjacent_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
output=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP5AdjacentWorkbenchGameTests.java"
if output.exists():raise RuntimeError("Duplicate CP5 v1.06 adjacent Forge GameTests")
output.parent.mkdir(parents=True,exist_ok=True)
output.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchBlockEntity;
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
public final class EclipseCP5AdjacentWorkbenchGameTests {
    private static final BlockPos TARGET=new BlockPos(1,2,1);
    private static final BlockPos NEIGHBOR=new BlockPos(2,2,1);
    private static EclipseMagiciansWorkbenchBlockEntity at(GameTestHelper h,BlockPos pos){
        h.setBlock(pos,AMBlocks.MAGICIANS_WORKBENCH.get());
        if(!(h.getLevel().getBlockEntity(h.absolutePos(pos))
             instanceof EclipseMagiciansWorkbenchBlockEntity machine))
            throw new AssertionError("Real Workbench BlockEntity missing");
        return machine;
    }
    private static Player player(GameTestHelper h){return h.makeMockPlayer();}
    @GameTest(template="empty",batch="eclipse_cp5_workbench_adjacency")
    public static void noUpgradeForbidsPull(GameTestHelper h){
        var target=at(h,TARGET);
        var source=at(h,NEIGHBOR);
        source.setItem(18,new ItemStack(Items.OAK_PLANKS,4));
        if(target.importAdjacentItem(player(h))
          ||!target.getItem(18).isEmpty()
          ||source.getItem(18).getCount()!=4){
            h.fail("Adjacency item transfer ran without actual stored upgrade");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench_adjacency")
    public static void oneUpgradePullMovesOneNotFive(GameTestHelper h){
        var target=at(h,TARGET);
        var source=at(h,NEIGHBOR);
        target.setUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_ADJ_INV,true);
        source.setItem(18,new ItemStack(Items.OAK_PLANKS,5));
        if(!target.importAdjacentItem(player(h))
           ||target.getItem(18).getCount()!=1
           ||source.getItem(18).getCount()!=4){
            h.fail("Adjacent pull duplicated or lost stack count");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench_adjacency")
    public static void fullTargetStorageNeverExtracts(GameTestHelper h){
        var target=at(h,TARGET);
        var source=at(h,NEIGHBOR);
        target.setUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_ADJ_INV,true);
        source.setItem(18,new ItemStack(Items.OAK_PLANKS,5));
        for(int i=18;i<=44;i++)
            target.setItem(i,new ItemStack(Items.DIAMOND_BLOCK,64));
        if(target.importAdjacentItem(player(h))
           ||source.getItem(18).getCount()!=5
           ||target.getItem(18).getCount()!=64){
            h.fail("Workbench extracted items even though storage was full");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench_adjacency")
    public static void pulledItemsCanBeActuallyCrafted(GameTestHelper h){
        var target=at(h,TARGET);
        var source=at(h,NEIGHBOR);
        Player player=player(h);
        target.setUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_ADJ_INV,true);
        source.setItem(18,new ItemStack(Items.OAK_PLANKS,4));
        if(!target.importAdjacentItem(player)
          ||!target.importAdjacentItem(player)
          ||target.getItem(18).getCount()!=2){
            h.fail("Cannot pull actual neighboring crafting ingredients");return;
        }
        target.removeItem(18,2);
        target.setItem(0,new ItemStack(Items.OAK_PLANKS));
        target.setItem(3,new ItemStack(Items.OAK_PLANKS));
        if(!target.craft(player,0)
          ||target.getItem(18).getItem()!=Items.STICK
          ||target.getItem(18).getCount()!=4
          ||source.getItem(18).getCount()!=2){
            h.fail("Workbench did not turn physically pulled ingredients into actual recipe");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench_adjacency")
    public static void storedAdjacentUpgradeAndImportedItemsRoundtripNBT(GameTestHelper h){
        var target=at(h,TARGET);
        var source=at(h,NEIGHBOR);
        target.setUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_ADJ_INV,true);
        source.setItem(18,new ItemStack(Items.OAK_PLANKS,5));
        if(!target.importAdjacentItem(player(h))){
            h.fail("Cannot seed NBT with actually imported item");return;
        }
        var tag=target.saveWithFullMetadata();
        var loaded=new EclipseMagiciansWorkbenchBlockEntity(
            h.absolutePos(TARGET),h.getLevel().getBlockState(h.absolutePos(TARGET)));
        loaded.load(tag);
        if(!loaded.getUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_ADJ_INV)
          ||loaded.getItem(18).getItem()!=Items.OAK_PLANKS
          ||loaded.getItem(18).getCount()!=1
          ||source.getItem(18).getCount()!=4){
            h.fail("Imported stack or upgrade state lost after world NBT reload");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP5 v1.06 five real neighbor-IItemHandler Forge GameTests for upgrade authorization, single item conservation, full storage, real crafting and NBT")
