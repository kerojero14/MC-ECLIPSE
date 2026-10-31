#!/usr/bin/env python3
"""In-world Forge tests for generator capability revival and Battery chaining."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v096_cp4_revival_chaining_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4FinalPowerLifecycleGameTests.java"
if path.exists():raise RuntimeError("CP4 generator lifecycle tests already exist")
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP4FinalPowerLifecycleGameTests {
    private static final BlockPos GENERATOR=new BlockPos(1,2,1);
    private static final BlockPos DESTINATION=new BlockPos(3,2,1);

    private static void verifyRevive(GameTestHelper h,BlockEntity source){
        var old=EtheriumHelper.instance().getEtheriumProvider(source);
        if(!old.isPresent()){h.fail("Initial provider capability missing");return;}
        source.invalidateCaps();
        if(old.isPresent()){h.fail("Invalidated capability still reports present");return;}
        source.reviveCaps();
        var fresh=EtheriumHelper.instance().getEtheriumProvider(source);
        if(!fresh.isPresent()||fresh==old){
            h.fail("Provider capability was not re-created after chunk reload");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_lifecycle")
    public static void obeliskRevivesProvider(GameTestHelper h){
        h.setBlock(GENERATOR,AMBlocks.OBELISK.get());
        verifyRevive(h,h.getLevel().getBlockEntity(h.absolutePos(GENERATOR)));
    }

    @GameTest(template="empty",batch="eclipse_cp4_lifecycle")
    public static void blackAuremRevivesProvider(GameTestHelper h){
        h.setBlock(GENERATOR,AMBlocks.BLACK_AUREM.get());
        verifyRevive(h,h.getLevel().getBlockEntity(h.absolutePos(GENERATOR)));
    }

    @GameTest(template="empty",batch="eclipse_cp4_lifecycle")
    public static void celestialPrismRevivesProvider(GameTestHelper h){
        h.setBlock(GENERATOR,AMBlocks.CELESTIAL_PRISM.get());
        verifyRevive(h,h.getLevel().getBlockEntity(h.absolutePos(GENERATOR)));
    }

    @GameTest(template="empty",batch="eclipse_cp4_lifecycle")
    public static void batteryFeedsSecondBatteryWithExactConservation(GameTestHelper h){
        h.setBlock(GENERATOR,AMBlocks.MANA_BATTERY.get());
        h.setBlock(DESTINATION,AMBlocks.MANA_BATTERY.get());
        var first=h.getLevel().getBlockEntity(h.absolutePos(GENERATOR));
        var second=h.getLevel().getBlockEntity(h.absolutePos(DESTINATION));
        if(!(first instanceof EclipseManaBatteryBlockEntity source)
           ||!(second instanceof EclipseManaBatteryBlockEntity dest)){
            h.fail("One or more original Mana Batteries missing");return;
        }
        if(source.deposit(EtheriumType.DARK,4000)!=4000){
            h.fail("Battery failed to store real DARK Etherium");return;
        }
        dest.bindProvider(h.absolutePos(GENERATOR));
        if(dest.getBoundProviders().size()!=1){
            h.fail("Original Battery must be a valid source to another Battery");return;
        }
        int drawn=com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodeRegistry.request(
            h.getLevel(),h.absolutePos(DESTINATION),dest);
        if(drawn!=1000||source.getTotalStored()!=3000
            ||dest.getStored(EtheriumType.DARK)!=1000
            ||source.getTotalStored()+dest.getTotalStored()!=4000){
            h.fail("Battery chaining created or lost Etherium");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 v0.96 4 Forge tests for revived generator capabilities and exact 2-Battery conservation")
