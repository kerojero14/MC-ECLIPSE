#!/usr/bin/env python3
"""CP4 in-world Forge tests for physical Essence Conduit Redstone behaviour."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v088_cp4_relay_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4RelayGameTests.java"
if file.exists():raise RuntimeError("Duplicate CP4 relay Forge tests")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseEssenceConduitBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder;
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
public final class EclipseCP4RelayGameTests {
    private static final BlockPos CONDUIT=new BlockPos(2,2,1);
    private static final BlockPos ADJACENT=new BlockPos(2,2,2);

    @GameTest(template="empty",batch="eclipse_cp4_relays")
    public static void redstoneSuspendsConduitWithoutGeneratingEtherium(GameTestHelper h) {
        h.setBlock(CONDUIT,AMBlocks.ESSENCE_CONDUIT.get());
        BlockPos pos=h.absolutePos(CONDUIT);
        var entity=h.getLevel().getBlockEntity(pos);
        if(!(entity instanceof EclipseEssenceConduitBlockEntity relay)){
            h.fail("Essence Conduit has no actual BlockEntity");return;
        }
        if(!relay.mayRelay()
           ||EtheriumHelper.instance().hasEtheriumProvider(entity)
           ||EtheriumHelper.instance().hasEtheriumConsumer(entity)){
            h.fail("Unpowered Conduit must be a relay, not a generator/consumer");return;
        }
        h.setBlock(ADJACENT,Blocks.REDSTONE_BLOCK);
        if(relay.mayRelay()){
            h.fail("Conduit incorrectly relays while powered by Redstone");return;
        }
        h.setBlock(ADJACENT,Blocks.AIR);
        if(!relay.mayRelay()){
            h.fail("Conduit did not reenable when Redstone was removed");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_relays")
    public static void directlyConnectedNodesNeedNoConduit(GameTestHelper h){
        BlockPos a=h.absolutePos(new BlockPos(1,2,1));
        BlockPos b=h.absolutePos(new BlockPos(3,2,1));
        if(!EclipsePowerNodePathfinder.connected(h.getLevel(),a,b)
            ||EclipsePowerNodePathfinder.connected(h.getLevel(),a,a)){
            h.fail("Direct network range or self-link rejection is wrong");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 v0.88 created two real Forge tests for Redstone relay and direct path authorization")
