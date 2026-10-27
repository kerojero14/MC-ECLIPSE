#!/usr/bin/env python3
"""CP4 Forge GameTests for shortest loaded route and fair source priority."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v090_cp4_path_priority_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4PriorityGameTests.java"
if file.exists():raise RuntimeError("Duplicate CP4 priority GameTests")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodeRegistry;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.SimpleEtheriumProvider;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP4PriorityGameTests {
    private static final BlockPos BATTERY=new BlockPos(1,2,1);
    private static final BlockPos LEFT=new BlockPos(3,2,1);
    private static final BlockPos RIGHT=new BlockPos(1,2,3);

    private static EclipseManaBatteryBlockEntity battery(GameTestHelper h){
        h.setBlock(BATTERY,AMBlocks.MANA_BATTERY.get());
        var be=h.getLevel().getBlockEntity(h.absolutePos(BATTERY));
        if(!(be instanceof EclipseManaBatteryBlockEntity battery))
            throw new AssertionError("Missing actual registered Mana Battery");
        return battery;
    }
    private static SimpleEtheriumProvider generator(GameTestHelper h,BlockPos pos){
        h.setBlock(pos,AMBlocks.OBELISK.get());
        var value=EtheriumHelper.instance().getEtheriumProvider(h.getLevel(),
                h.absolutePos(pos)).resolve().orElseThrow();
        if(!(value instanceof SimpleEtheriumProvider source))
            throw new AssertionError("Missing real Obelisk Etherium");
        source.set(5000);
        return source;
    }
    @GameTest(template="empty",batch="eclipse_cp4_priority")
    public static void equalDistanceGeneratorsShareTwoRequests(GameTestHelper h){
        var battery=battery(h);
        var a=generator(h,LEFT);
        var b=generator(h,RIGHT);
        battery.bindProvider(h.absolutePos(LEFT));
        battery.bindProvider(h.absolutePos(RIGHT));
        if(battery.getSourceCandidates().size()!=2
           ||battery.getSourceCandidates().get(0).relayHops()!=0
           ||battery.getSourceCandidates().get(1).relayHops()!=0){
            h.fail("Same-hop source graph priority incorrect");return;
        }
        var level=h.getLevel();
        var pos=h.absolutePos(BATTERY);
        int first=EclipsePowerNodeRegistry.request(level,pos,battery);
        int second=EclipsePowerNodeRegistry.request(level,pos,battery);
        if(first!=1000 ||second!=1000||a.getAmount()!=4000||b.getAmount()!=4000
           ||battery.getTotalStored()!=2000||battery.getSourceCursor()!=2){
            h.fail("Equal-hop generators not fairly and exactly allocated 1000 each");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_priority")
    public static void rotationCursorPersistsExactWorldSave(GameTestHelper h){
        var battery=battery(h);
        generator(h,LEFT);
        battery.bindProvider(h.absolutePos(LEFT));
        if(EclipsePowerNodeRegistry.request(h.getLevel(),h.absolutePos(BATTERY),battery)!=1000){
            h.fail("Could not perform original 1000 Etherium transfer");return;
        }
        var data=battery.saveWithFullMetadata();
        var restored=new EclipseManaBatteryBlockEntity(h.absolutePos(BATTERY),
                  h.getLevel().getBlockState(h.absolutePos(BATTERY)));
        restored.load(data);
        if(restored.getSourceCursor()!=1
           ||restored.getTotalStored()!=1000
           ||!restored.getLinkPositions().contains(h.absolutePos(LEFT))){
            h.fail("Server save lost priority fairness cursor, battery charge, or Wrench link");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_priority")
    public static void directRouteHasNoPhysicalRelayHops(GameTestHelper h){
        var battery=battery(h);
        generator(h,LEFT);
        int hops=EclipsePowerNodePathfinder.distanceInHops(
                    h.getLevel(),h.absolutePos(BATTERY),h.absolutePos(LEFT));
        if(hops!=0 ||!EclipsePowerNodePathfinder.connected(
                   h.getLevel(),h.absolutePos(BATTERY),h.absolutePos(LEFT))){
            h.fail("Direct source needs 0 relays and must be connected");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 v0.90 wrote three Forge GameTests for fair round-robin, exact NBT and shortest paths")
