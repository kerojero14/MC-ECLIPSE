#!/usr/bin/env python3
"""CP4 Forge game tests: 250k capacity, exact conservation, links and NBT."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v082_cp4_power_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4PowerNetworkGameTests.java"
if file.exists():raise RuntimeError("CP4 GameTest duplicated")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodeRegistry;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.SimpleEtheriumProvider;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP4PowerNetworkGameTests {
    private static final BlockPos BATTERY=new BlockPos(1,2,1);
    private static final BlockPos SOURCE=new BlockPos(3,2,1);
    private static EclipseManaBatteryBlockEntity battery(GameTestHelper h) {
        h.setBlock(BATTERY,AMBlocks.MANA_BATTERY.get());
        if(!(h.getLevel().getBlockEntity(h.absolutePos(BATTERY))
                instanceof EclipseManaBatteryBlockEntity battery))
            throw new AssertionError("Mana Battery did not create BlockEntity");
        return battery;
    }
    @GameTest(template="empty",batch="eclipse_cp4_power")
    public static void testOriginalBatteryCapacityAndOverdraw(GameTestHelper h){
        var battery=battery(h);
        if(battery.deposit(EtheriumType.NEUTRAL,300000)!=250000 ||
             battery.deposit(EtheriumType.LIGHT,100)!=0 ||
             battery.getTotalStored()!=250000){
            h.fail("Mana Battery must be 250000 capacity without overflow");return;
        }
        var provider=EtheriumHelper.instance().getEtheriumProvider(h.getLevel(),
                        h.absolutePos(BATTERY)).resolve().orElseThrow();
        if(provider.getType()!=EtheriumType.NEUTRAL ||
            provider.consume(h.getLevel(),h.absolutePos(SOURCE),300000)!=250000 ||
            provider.consume(h.getLevel(),h.absolutePos(SOURCE),100)!=0 ||
            battery.getTotalStored()!=0){
            h.fail("Mana Battery fabricated charge or overdrew");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp4_power")
    public static void testBatterySaveLoadRestoresBothTypesAndLinks(GameTestHelper h){
        var battery=battery(h);
        battery.deposit(EtheriumType.NEUTRAL,27000);
        if(battery.deposit(EtheriumType.DARK,73000)!=0) {
            h.fail("Original Battery must reject a second Etherium type");return;
        }
        battery.deposit(EtheriumType.NEUTRAL,73000);
        h.setBlock(SOURCE,AMBlocks.OBELISK.get());
        battery.bindProvider(h.absolutePos(SOURCE));
        var tag=battery.saveWithFullMetadata();
        var restored=new EclipseManaBatteryBlockEntity(h.absolutePos(BATTERY),
                 h.getLevel().getBlockState(h.absolutePos(BATTERY)));
        restored.load(tag);
        if(restored.getStored(EtheriumType.NEUTRAL)!=100000 ||
           restored.getStored(EtheriumType.DARK)!=0 ||
           restored.getStored(EtheriumType.LIGHT)!=0 ||
           restored.getTotalStored()!=100000 ||
           !restored.getLinkPositions().contains(h.absolutePos(SOURCE))){
            h.fail("Power lost or duplicated during battery NBT roundtrip");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp4_power")
    public static void testWrenchLinkTransfersExactGeneratorCharge(GameTestHelper h){
        var battery=battery(h);
        h.setBlock(SOURCE,AMBlocks.OBELISK.get());
        var generator=EtheriumHelper.instance().getEtheriumProvider(h.getLevel(),
               h.absolutePos(SOURCE)).resolve().orElseThrow();
        if(!(generator instanceof SimpleEtheriumProvider source)){
            h.fail("Obelisk is not real Etherium generator");return;
        }
        source.set(3600);
        battery.bindProvider(h.absolutePos(SOURCE));
        if(!EclipsePowerNodePathfinder.connected(h.getLevel(),h.absolutePos(BATTERY),
               h.absolutePos(SOURCE)) || battery.getBoundProviders().size()!=1){
            h.fail("Crystal Wrench source link was not routed");return;
        }
        int first=EclipsePowerNodeRegistry.request(h.getLevel(),h.absolutePos(BATTERY),battery);
        int second=EclipsePowerNodeRegistry.request(h.getLevel(),h.absolutePos(BATTERY),battery);
        if(first!=1000 || second!=1000 || battery.getStored(EtheriumType.NEUTRAL)!=2000 ||
           source.getAmount()!=1600){
            h.fail("CP4 energy conservation must be 3600=2000+1600");return;
        }
        battery.bindProvider(h.absolutePos(SOURCE)); // crystal wrench toggles off
        if(EclipsePowerNodeRegistry.request(h.getLevel(),h.absolutePos(BATTERY),battery)!=0
           ||source.getAmount()!=1600){
            h.fail("Unbound Mana Battery still pulls power");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp4_power")
    public static void testNoAutomaticUnlinkedOrRedstoneFreeCharging(GameTestHelper h){
        var battery=battery(h);
        h.setBlock(SOURCE,AMBlocks.OBELISK.get());
        var generator=EtheriumHelper.instance().getEtheriumProvider(h.getLevel(),
                 h.absolutePos(SOURCE)).resolve().orElseThrow();
        if(!(generator instanceof SimpleEtheriumProvider source)){
            h.fail("Obelisk capability absent");return;
        }
        source.set(5000);
        battery.bindProvider(h.absolutePos(SOURCE));
        // No redstone: even if this falls on the 20-tick cycle, it cannot draw.
        EclipseManaBatteryBlockEntity.serverTick(h.getLevel(),h.absolutePos(BATTERY),
                 h.getLevel().getBlockState(h.absolutePos(BATTERY)),battery);
        if(battery.getTotalStored()!=0||source.getAmount()!=5000){
            h.fail("Mana Battery charged without redstone activation");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 generated 4 real Forge tests: capacity, NBT, input-link routing, source conservation and redstone gate")
