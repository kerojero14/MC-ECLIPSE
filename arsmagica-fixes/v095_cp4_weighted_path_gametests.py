#!/usr/bin/env python3
"""Forge GameTests for weighted historical PowerNode costs and priority."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v095_cp4_weighted_path_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4WeightedRouteGameTests.java"
if f.exists():raise RuntimeError("CP4 v0.95 weighted tests already installed")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder;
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
public final class EclipseCP4WeightedRouteGameTests {
    private static final BlockPos BATTERY=new BlockPos(1,2,1);
    private static final BlockPos NEAR=new BlockPos(2,2,1);
    private static final BlockPos FAR=new BlockPos(4,2,1);
    private static EclipseManaBatteryBlockEntity battery(GameTestHelper h){
        h.setBlock(BATTERY,AMBlocks.MANA_BATTERY.get());
        var b=h.getLevel().getBlockEntity(h.absolutePos(BATTERY));
        if(!(b instanceof EclipseManaBatteryBlockEntity real))
            throw new AssertionError("Missing registered Mana Battery");
        return real;
    }
    private static void generator(GameTestHelper h,BlockPos pos){
        h.setBlock(pos,AMBlocks.OBELISK.get());
        var be=h.getLevel().getBlockEntity(h.absolutePos(pos));
        var provider=EtheriumHelper.instance().getEtheriumProvider(be).resolve().orElseThrow();
        if(!(provider instanceof SimpleEtheriumProvider charge))
            throw new AssertionError("Expected real Obelisk generator");
        charge.set(8000);
    }
    @GameTest(template="empty",batch="eclipse_cp4_weighted")
    public static void directRouteUsesOriginalSquareDistance(GameTestHelper h){
        battery(h);
        generator(h,NEAR);
        var route=EclipsePowerNodePathfinder.weightedRoute(
            h.getLevel(),h.absolutePos(NEAR),h.absolutePos(BATTERY));
        if(route==null||route.relayHops()!=0||route.squaredDistance()!=1){
            h.fail("Original A* g()/h() uses squared distance (1 for adjacent)");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp4_weighted")
    public static void nearestWeightedGeneratorAppearsFirst(GameTestHelper h){
        var b=battery(h);
        generator(h,NEAR);
        generator(h,FAR);
        b.bindProvider(h.absolutePos(NEAR));
        b.bindProvider(h.absolutePos(FAR));
        var candidates=b.getSourceCandidates();
        if(candidates.size()!=2
           ||!candidates.get(0).position().equals(h.absolutePos(NEAR))
           ||candidates.get(0).squaredDistance()!=1
           ||candidates.get(1).squaredDistance()!=9){
            h.fail("CP4 power-source routing ignored original squared-distance weight");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp4_weighted")
    public static void invalidSameNodeNeverCountsAsValidRoute(GameTestHelper h){
        battery(h);
        var pos=h.absolutePos(BATTERY);
        if(EclipsePowerNodePathfinder.weightedRoute(h.getLevel(),pos,pos)!=null){
            h.fail("Invalid source=destination was accepted");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 v0.95 weighted routing: 3 Forge GameTests registered")
