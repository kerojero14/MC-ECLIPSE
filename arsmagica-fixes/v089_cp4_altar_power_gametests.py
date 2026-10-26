#!/usr/bin/env python3
"""CP4 Forge GameTests: real Altar power link lifecycle and capabilities."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v089_cp4_altar_power_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4AltarPowerGraphGameTests.java"
if file.exists():raise RuntimeError("Duplicate CP4 Altar graph suite")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.AltarCoreBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP4AltarPowerGraphGameTests {
    private static final BlockPos ALTAR=new BlockPos(1,2,1);
    private static final BlockPos SOURCE=new BlockPos(3,2,1);

    private static AltarCoreBlockEntity altar(GameTestHelper h){
        h.setBlock(ALTAR,AMBlocks.ALTAR_CORE.get());
        var tile=h.getLevel().getBlockEntity(h.absolutePos(ALTAR));
        if(!(tile instanceof AltarCoreBlockEntity altar))
            throw new AssertionError("No real Crafting Altar BlockEntity");
        return altar;
    }

    @GameTest(template="empty",batch="eclipse_cp4_altar_network")
    public static void altarReceivesNearbyBoundGenerator(GameTestHelper h){
        var altar=altar(h);
        h.setBlock(SOURCE,AMBlocks.OBELISK.get());
        altar.bindProvider(h.absolutePos(SOURCE));
        if(altar.getBoundProviders().size()!=1){
            h.fail("Linked, adjacent Obelisk cannot provide Etherium to Altar");return;
        }
        altar.bindProvider(h.absolutePos(SOURCE));
        if(!altar.getBoundProviders().isEmpty()){
            h.fail("Crystal Wrench unbind did not remove Altar source");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_altar_network")
    public static void removedGeneratorIsNeverStillUsable(GameTestHelper h){
        var altar=altar(h);
        h.setBlock(SOURCE,AMBlocks.OBELISK.get());
        altar.bindProvider(h.absolutePos(SOURCE));
        if(altar.getBoundProviders().size()!=1){
            h.fail("Obelisk not linked");return;
        }
        h.setBlock(SOURCE,Blocks.AIR);
        if(!altar.getBoundProviders().isEmpty()){
            h.fail("Removed source survived in active provider graph");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_altar_network")
    public static void altarCapabilityExpiresOnChunkUnloadAndRevives(GameTestHelper h){
        var altar=altar(h);
        var old=EtheriumHelper.instance().getEtheriumConsumer(altar);
        if(!old.isPresent()){h.fail("Crafting Altar consumer capability missing");return;}
        altar.invalidateCaps();
        if(old.isPresent()){
            h.fail("Unloaded Crafting Altar retained stale consumer handle");return;
        }
        altar.reviveCaps();
        var fresh=EtheriumHelper.instance().getEtheriumConsumer(altar);
        if(!fresh.isPresent()){
            h.fail("Crafting Altar consumer capability did not revive");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 v0.89 created three Forge Crafting Altar network GameTests")
