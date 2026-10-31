#!/usr/bin/env python3
"""Forge in-world tests for original Mana Battery comparator values."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v092_cp4_comparator_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4ComparatorGameTests.java"
if file.exists():raise RuntimeError("Duplicate CP4 comparator GameTests")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP4ComparatorGameTests {
    private static final BlockPos POS=new BlockPos(1,2,1);
    private static EclipseManaBatteryBlockEntity battery(GameTestHelper h){
        h.setBlock(POS,AMBlocks.MANA_BATTERY.get());
        var tile=h.getLevel().getBlockEntity(h.absolutePos(POS));
        if(!(tile instanceof EclipseManaBatteryBlockEntity value))
            throw new AssertionError("Registered Mana Battery BE unavailable");
        return value;
    }
    private static int actualSignal(GameTestHelper h){
        var level=h.getLevel();
        var pos=h.absolutePos(POS);
        var state=level.getBlockState(pos);
        if(!state.hasAnalogOutputSignal())throw new AssertionError("Battery missing analog comparator support");
        return state.getAnalogOutputSignal(level,pos);
    }
    @GameTest(template="empty",batch="eclipse_cp4_comparator")
    public static void historicalComparatorUsesFloorNotRound(GameTestHelper h){
        var battery=battery(h);
        if(actualSignal(h)!=0||battery.deposit(EtheriumType.NEUTRAL,16666)!=16666
           ||actualSignal(h)!=0){
            h.fail("Original comparator must be zero below first 1/15th threshold");return;
        }
        if(battery.deposit(EtheriumType.NEUTRAL,1)!=1||actualSignal(h)!=1){
            h.fail("Original comparator must produce 1 at 16,667/250,000");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp4_comparator")
    public static void batteryFullSignalExactlyFifteen(GameTestHelper h){
        var battery=battery(h);
        battery.deposit(EtheriumType.DARK,249999);
        if(actualSignal(h)!=14){
            h.fail("Nearly full Mana Battery must signal 14, not 15");return;
        }
        battery.deposit(EtheriumType.DARK,1);
        if(actualSignal(h)!=15){
            h.fail("Fully charged Mana Battery must signal maximum 15");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp4_comparator")
    public static void comparatorFallsAfterConsumerWithdrawal(GameTestHelper h){
        var battery=battery(h);
        battery.deposit(EtheriumType.LIGHT,200000);
        var provider=EtheriumHelper.instance().getEtheriumProvider(
            h.getLevel(),h.absolutePos(POS)).resolve().orElseThrow();
        int before=actualSignal(h);
        int drawn=provider.consume(h.getLevel(),h.absolutePos(new BlockPos(3,2,1)),100000);
        int after=actualSignal(h);
        if(before!=12||drawn!=100000||after!=6||battery.getTotalStored()!=100000){
            h.fail("Battery comparator failed to update after Etherium spend");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 v0.92 three Forge tests for exact battery comparator 0..15 and withdrawal updates")
