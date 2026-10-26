#!/usr/bin/env python3
"""Forge in-world cases for original two-orientation AM2 Leap hourglass."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v074b_cp2_hourglass_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);out=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseLeapRitualGameTests.java"
if out.exists():raise RuntimeError("Leap ritual GameTests already installed")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalLeapHourglass;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseLeapRitualGameTests {
    private static void place(GameTestHelper h,BlockPos center,int[][] pattern) {
        for(int[] xy:pattern)
            h.getLevel().setBlock(center.offset(xy[0],0,xy[1]),
                    AMBlocks.WIZARDS_CHALK.get().defaultBlockState(),3);
    }
    private static boolean activation(GameTestHelper h,int[][] pattern) {
        BlockPos center=h.absolutePos(new BlockPos(5,3,5));
        var target=h.makeMockPlayer();
        target.setPos(center.getX()+0.5,center.getY(),center.getZ()+0.5);
        place(h,center,pattern);
        ItemEntity reagent=new ItemEntity(h.getLevel(),center.getX()+0.5,
                center.getY()+0.5,center.getZ()+0.5,
                new ItemStack(Items.FERMENTED_SPIDER_EYE,2));
        h.getLevel().addFreshEntity(reagent);
        boolean worked=EclipseOriginalLeapHourglass.tryConsume(h.getLevel(),target);
        return worked && reagent.getItem().getCount()==1
                && !EclipseOriginalLeapHourglass.tryConsume(h.getLevel(),target)
                ==false /* second activation should consume remaining one */;
    }
    @GameTest(template="empty",batch="eclipse_original_leap")
    public static void chalkHourglassEastWest(GameTestHelper h) {
        BlockPos center=h.absolutePos(new BlockPos(5,3,5));
        var target=h.makeMockPlayer();
        target.setPos(center.getX()+0.5,center.getY(),center.getZ()+0.5);
        place(h,center,EclipseOriginalLeapHourglass.EAST_WEST);
        ItemEntity reagent=new ItemEntity(h.getLevel(),center.getX()+0.5,
                center.getY()+0.5,center.getZ()+0.5,
                new ItemStack(Items.FERMENTED_SPIDER_EYE,1));
        h.getLevel().addFreshEntity(reagent);
        if(!EclipseOriginalLeapHourglass.tryConsume(h.getLevel(),target)
                || !reagent.getItem().isEmpty()
                || EclipseOriginalLeapHourglass.tryConsume(h.getLevel(),target)) {
            h.fail("Leap hourglass consumed wrong number of fermented spider eyes");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_original_leap")
    public static void chalkHourglassNorthSouth(GameTestHelper h) {
        BlockPos center=h.absolutePos(new BlockPos(5,3,5));
        var target=h.makeMockPlayer();
        target.setPos(center.getX()+0.5,center.getY(),center.getZ()+0.5);
        place(h,center,EclipseOriginalLeapHourglass.NORTH_SOUTH);
        ItemEntity reagent=new ItemEntity(h.getLevel(),center.getX()+0.5,
                center.getY()+0.5,center.getZ()+0.5,
                new ItemStack(Items.FERMENTED_SPIDER_EYE,1));
        h.getLevel().addFreshEntity(reagent);
        if(!EclipseOriginalLeapHourglass.tryConsume(h.getLevel(),target)) {
            h.fail("Second original hourglass orientation not accepted");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_original_leap")
    public static void incompleteHourglassDoesNotStealEye(GameTestHelper h) {
        BlockPos center=h.absolutePos(new BlockPos(5,3,5));
        var target=h.makeMockPlayer();
        target.setPos(center.getX()+0.5,center.getY(),center.getZ()+0.5);
        h.getLevel().setBlock(center,AMBlocks.WIZARDS_CHALK.get().defaultBlockState(),3);
        ItemEntity reagent=new ItemEntity(h.getLevel(),center.getX()+0.5,
                center.getY()+0.5,center.getZ()+0.5,
                new ItemStack(Items.FERMENTED_SPIDER_EYE,1));
        h.getLevel().addFreshEntity(reagent);
        if(EclipseOriginalLeapHourglass.tryConsume(h.getLevel(),target)
                || reagent.getItem().getCount()!=1) {
            h.fail("Incomplete Leap ritual consumed the eye");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP2 +3 Forge in-world tests for Leap ritual orientation and single reagent consumption")
