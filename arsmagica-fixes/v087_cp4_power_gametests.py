#!/usr/bin/env python3
"""Forge tests for v0.87 power conservation, storage and network authorization.

Every test uses real registered Forge BlockEntities and provider capabilities.
No artificial substitute for Etherium is installed.
"""
from pathlib import Path
import sys

if len(sys.argv)!=2:raise SystemExit("Usage: v087_cp4_power_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4PowerIntegrityGameTests.java"
if file.exists():raise RuntimeError("CP4 v0.87 GameTest class already present")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;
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
public final class EclipseCP4PowerIntegrityGameTests {
    private static final BlockPos BATTERY = new BlockPos(1,2,1);
    private static final BlockPos SOURCE1 = new BlockPos(3,2,1);
    private static final BlockPos SOURCE2 = new BlockPos(1,2,3);

    private static EclipseManaBatteryBlockEntity battery(GameTestHelper h) {
        h.setBlock(BATTERY,AMBlocks.MANA_BATTERY.get());
        var at=h.getLevel().getBlockEntity(h.absolutePos(BATTERY));
        if(!(at instanceof EclipseManaBatteryBlockEntity entity))
            throw new AssertionError("Mana Battery does not have its registered BlockEntity");
        return entity;
    }
    private static SimpleEtheriumProvider generator(GameTestHelper h, BlockPos relative) {
        h.setBlock(relative,AMBlocks.OBELISK.get());
        var source=EtheriumHelper.instance().getEtheriumProvider(
            h.getLevel(),h.absolutePos(relative)).resolve().orElseThrow();
        if(!(source instanceof SimpleEtheriumProvider provider))
            throw new AssertionError("Obelisk is missing its real stored-Etherium capability");
        return provider;
    }

    @GameTest(template="empty",batch="eclipse_cp4_power_integrity")
    public static void multipleGeneratorsRespectSingleChargeLimit(GameTestHelper h) {
        var battery=battery(h);
        var left=generator(h,SOURCE1);
        var right=generator(h,SOURCE2);
        left.set(9000);
        right.set(7000);
        battery.bindProvider(h.absolutePos(SOURCE1));
        battery.bindProvider(h.absolutePos(SOURCE2));
        int transferred=EclipsePowerNodeRegistry.request(h.getLevel(),h.absolutePos(BATTERY),battery);
        if(transferred!=1000 || battery.getTotalStored()!=1000
           ||left.getAmount()+right.getAmount()!=15000){
            h.fail("CP4 battery rate exceeded 1000/request or energy ledger diverged");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_power_integrity")
    public static void wrongDestinationCanNeverCharge(GameTestHelper h) {
        var battery=battery(h);
        var source=generator(h,SOURCE1);
        source.set(6000);
        battery.bindProvider(h.absolutePos(SOURCE1));
        int wrong=EclipsePowerNodeRegistry.request(h.getLevel(),h.absolutePos(SOURCE1),battery);
        if(wrong!=0||source.getAmount()!=6000||battery.getTotalStored()!=0){
            h.fail("CP4 request accepted a mismatched battery destination");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_power_integrity")
    public static void corruptedMultiTypeNBTDoesNotCreateMixedBattery(GameTestHelper h) {
        var battery=battery(h);
        var save=battery.saveWithFullMetadata();
        save.putInt("cp4_etherium_light",210000);
        save.putInt("cp4_etherium_neutral",160000);
        save.putInt("cp4_etherium_dark",140000);
        var loaded=new EclipseManaBatteryBlockEntity(h.absolutePos(BATTERY),
                     h.getLevel().getBlockState(h.absolutePos(BATTERY)));
        loaded.load(save);
        if(loaded.getStored(EtheriumType.LIGHT)!=210000
           ||loaded.getStored(EtheriumType.NEUTRAL)!=0
           ||loaded.getStored(EtheriumType.DARK)!=0
           ||loaded.getTotalStored()!=210000){
            h.fail("Corrupt battery NBT bypassed single-type rule or 250k capacity");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_power_integrity")
    public static void emptyBatteryMaySwitchEtheriumType(GameTestHelper h){
        var battery=battery(h);
        if(battery.deposit(EtheriumType.NEUTRAL,100)!=100
           ||battery.deposit(EtheriumType.DARK,300)!=0){
            h.fail("Original single-type battery accepted different type while charged");return;
        }
        var output=EtheriumHelper.instance().getEtheriumProvider(
            h.getLevel(),h.absolutePos(BATTERY)).resolve().orElseThrow();
        if(output.consume(h.getLevel(),h.absolutePos(SOURCE1),100)!=100
           ||battery.deposit(EtheriumType.DARK,300)!=300
           ||battery.getStored(EtheriumType.DARK)!=300
           ||battery.getStored(EtheriumType.NEUTRAL)!=0){
            h.fail("Battery cannot change family after complete emptying");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_power_integrity")
    public static void batteryProviderRejectsRemoteUnroutedRequest(GameTestHelper h) {
        var battery=battery(h);
        battery.deposit(EtheriumType.NEUTRAL,3500);
        var source=EtheriumHelper.instance().getEtheriumProvider(
             h.getLevel(),h.absolutePos(BATTERY)).resolve().orElseThrow();
        // Far from the battery without any intermediate Conduit relays.
        BlockPos distant=h.absolutePos(new BlockPos(80,2,1));
        if(source.consume(h.getLevel(),distant,1000)!=0
           ||battery.getTotalStored()!=3500){
            h.fail("Energy was withdrawn remotely without a network path");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_power_integrity")
    public static void batteryLinksSurviveButCanBeUnbound(GameTestHelper h){
        var battery=battery(h);
        generator(h,SOURCE1);
        battery.bindProvider(h.absolutePos(SOURCE1));
        if(battery.getLinkPositions().size()!=1){
            h.fail("Crystal Wrench could not create a power link");return;
        }
        battery.bindProvider(h.absolutePos(SOURCE1));
        if(!battery.getLinkPositions().isEmpty()){
            h.fail("Repeated Crystal Wrench click failed to unbind provider");return;
        }
        battery.bindProvider(h.absolutePos(BATTERY));
        if(!battery.getLinkPositions().isEmpty()){
            h.fail("Battery may never bind itself as source");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 v0.87 wrote six Forge in-world tests for rate, conservation, NBT, network authorization and links")
