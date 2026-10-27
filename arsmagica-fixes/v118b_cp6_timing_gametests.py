#!/usr/bin/env python3
"""CP6 v1.18b – source-defined Forge GameTests for original operation timing.
No GameTest or Java compilation success is implied by writing these methods.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit(
    "Usage: v118b_cp6_timing_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6TimingGameTests.java"
if p.exists():raise RuntimeError("CP6 timing tests already exist")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerTiming;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP6TimingGameTests {
    private static final BlockPos POS=new BlockPos(3,2,3);

    @GameTest(template="empty",batch="eclipse_cp6_timing")
    public static void originalThirteenPoweredIntervals(GameTestHelper h){
        int[] expected={10,10,200,600,200,300,2000,1,1,100,1,1,2000};
        for(int i=0;i<13;i++){
            if(EclipseFlickerTiming.interval(i,true,0)!=expected[i]){
                h.fail("Original AM2 powered tick interval mismatch mode "+i);return;
            }
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_timing")
    public static void originalUnpoweredIntervalsRemainAvailable(GameTestHelper h){
        int[] expected={20,10,200,600,200,3600,2000,20,1,100,100,20,2000};
        for(int i=0;i<13;i++){
            if(EclipseFlickerTiming.interval(i,false,0)!=expected[i]){
                h.fail("Original AM2 unpowered tick interval mismatch mode "+i);return;
            }
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_timing")
    public static void lightningUpgradesUseEachHistoricalDiscount(GameTestHelper h){
        if(EclipseFlickerTiming.interval(0,true,1)!=7
            ||EclipseFlickerTiming.interval(5,true,2)!=75
            ||EclipseFlickerTiming.interval(6,true,1)!=1600
            ||EclipseFlickerTiming.interval(12,true,1)!=1500){
            h.fail("Original Lightning/Flicker activation discounts differ");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_timing")
    public static void adjacentJarReallyBoostsMainOperator(GameTestHelper h){
        h.setBlock(POS,AMBlocks.FLICKER_HABITAT.get());
        h.setBlock(POS.east(),AMBlocks.FLICKER_HABITAT.get());
        FlickerHabitatBlockEntity main=(FlickerHabitatBlockEntity)h.getBlockEntity(POS);
        FlickerHabitatBlockEntity boost=(FlickerHabitatBlockEntity)h.getBlockEntity(POS.east());
        ItemStack focus=new ItemStack(AMItems.FLICKER_FOCUS.get());
        ItemStack jar=new ItemStack(AMItems.FLICKER_JAR.get());
        if(!EclipseFlickerJarItem.fill(jar,"lightning")
          ||!main.insertControl(focus) ||!boost.insertControl(jar)
          ||main.getLightningUpgradeCount()!=1 ||main.getOriginalOperationInterval()!=7){
            h.fail("Real adjacent filled Lightning jar did not speed Item Transport");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_timing")
    public static void removingFocusStopsOperatorEvenIfModeWasSelected(GameTestHelper h){
        h.setBlock(POS,AMBlocks.FLICKER_HABITAT.get());
        FlickerHabitatBlockEntity main=(FlickerHabitatBlockEntity)h.getBlockEntity(POS);
        ItemStack focus=new ItemStack(AMItems.FLICKER_FOCUS.get());
        focus.getOrCreateTag().putInt(FlickerFocusItem.MODE,9);
        if(!main.insertControl(focus)
          ||main.getOperatorMode()!=9
          ||main.extractControl().isEmpty()
          ||main.hasInstalledFocus()){
            h.fail("No real Focus should remain active after it was removed");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("CP6 v1.18b: five real Forge timing/upgrade GameTest methods staged (not executed)")
