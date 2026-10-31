#!/usr/bin/env python3
"""CP6 v1.20: five additional Forge GameTests for original operator timing and
real adjacent affinity jar integration. GameTest SOURCE ONLY pending Forge.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v120_cp6_flicker_integration_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6FlickerIntegrationGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP6 integration test file already exists")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerTiming;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.List;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP6FlickerIntegrationGameTests {
    private static final BlockPos ORIGIN=new BlockPos(2,2,2);
    private static FlickerHabitatBlockEntity habitat(GameTestHelper h,BlockPos p){
        h.setBlock(p,AMBlocks.FLICKER_HABITAT.get());
        return (FlickerHabitatBlockEntity)h.getBlockEntity(p);
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_integration")
    public static void allThirteenModesHaveHistoricalIntervals(GameTestHelper h){
        int[] base={10,10,200,600,200,300,2000,1,1,100,1,1,2000};
        for(int mode=0;mode<base.length;mode++)
            if(EclipseFlickerTiming.interval(mode,true,List.of())!=base[mode]){
                h.fail("Wrong historical interval for mode "+mode);return;
            }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_integration")
    public static void lightningJarsSpeedRealOperators(GameTestHelper h){
        var adjacent=habitat(h,ORIGIN.east());
        var installed=EclipseFlickerJarItem.filled(AMItems.ECLIPSE_FLICKER_JAR.get(),"lightning");
        if(!adjacent.getOriginalOperatorSlot().insertItem(0,installed,false).isEmpty()){
            h.fail("Filled lightning Jar rejected by real one-slot Habitat");return;
        }
        var main=habitat(h,ORIGIN);
        var upgrades=main.getNeighborUpgradeAffinities();
        if(!upgrades.contains("lightning")
                ||EclipseFlickerTiming.interval(0,true,upgrades)!=7
                ||EclipseFlickerTiming.interval(5,true,upgrades)!=150){
            h.fail("Real neighbor Jar does not affect historical operator rate");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_integration")
    public static void multipleAdjacentJarsHaveDistinctEffects(GameTestHelper h){
        var jar=EclipseFlickerJarItem.filled(AMItems.ECLIPSE_FLICKER_JAR.get(),"lightning");
        var one=habitat(h,ORIGIN.east());
        var two=habitat(h,ORIGIN.west());
        one.getOriginalOperatorSlot().insertItem(0,jar.copy(),false);
        two.getOriginalOperatorSlot().insertItem(0,jar.copy(),false);
        var main=habitat(h,ORIGIN);
        var effects=main.getNeighborUpgradeAffinities();
        if(effects.size()!=2 ||EclipseFlickerTiming.interval(0,true,effects)!=4
            ||EclipseFlickerTiming.interval(12,true,effects)!=1125){
            h.fail("Neighbor upgrade direction multiplicity lost");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_integration")
    public static void emptyJarCannotActAsAffinityUpgrade(GameTestHelper h){
        var one=habitat(h,ORIGIN.east());
        var emptyJar=new ItemStack(AMItems.ECLIPSE_FLICKER_JAR.get());
        if(one.getOriginalOperatorSlot().insertItem(0,emptyJar,true).isEmpty()){
            h.fail("Empty Jar must not masquerade as filled upgrade");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_integration")
    public static void unpoweredRatesAreSeparateFromPoweredRates(GameTestHelper h){
        if(EclipseFlickerTiming.interval(0,false,List.of())!=20
           ||EclipseFlickerTiming.interval(5,false,List.of())!=3600
           ||EclipseFlickerTiming.interval(7,false,List.of())!=20
           ||EclipseFlickerTiming.interval(10,false,List.of())!=100
           ||EclipseFlickerTiming.interval(11,false,List.of())!=20){
            h.fail("Original unpowered operator timing was replaced by powered timing");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.119")!=1:raise RuntimeError("v1.20 follows v1.19")
props.write_text(v.replace("mod_version=1.5.0-restored.119",
                           "mod_version=1.5.0-restored.120"),encoding="utf-8")
print("PASS CP6 v1.20: five source in-world GameTests; 25 total newly defined CP6 tests, none executed")
