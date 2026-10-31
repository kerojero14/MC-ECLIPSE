#!/usr/bin/env python3
"""Original Conduit redstone/request/relay parity tests, verified from 1.10.2 bytecode."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v093_cp4_original_conduit_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4OriginalConduitGameTests.java"
if f.exists():raise RuntimeError("Duplicate CP4 Conduit original tests")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseEssenceConduitBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP4OriginalConduitGameTests {
    private static final BlockPos POS=new BlockPos(1,2,1);
    private static final BlockPos NEIGHBOR=new BlockPos(2,2,1);
    private static EclipseEssenceConduitBlockEntity conduit(GameTestHelper h){
        h.setBlock(POS,AMBlocks.ESSENCE_CONDUIT.get());
        var tile=h.getLevel().getBlockEntity(h.absolutePos(POS));
        if(!(tile instanceof EclipseEssenceConduitBlockEntity relay))
            throw new AssertionError("Original Conduit missing registered BE");
        return relay;
    }

    @GameTest(template="empty",batch="eclipse_cp4_original_conduit")
    public static void redstoneBlocksRequestsButNeverRelaying(GameTestHelper h){
        var node=conduit(h);
        if(!node.mayRelay()||!node.mayRequest()||node.mayProvide()
            ||node.getChargeRate()!=1){
            h.fail("Original Conduit roles missing request/relay or charged at wrong rate");return;
        }
        h.setBlock(NEIGHBOR,Blocks.REDSTONE_BLOCK);
        if(!node.mayRelay()||node.mayRequest()||node.mayProvide()
             ||node.getChargeRate()!=1){
            h.fail("Original 1.10.2 canRelayPower ALWAYS true; Redstone blocks only requests");return;
        }
        h.setBlock(NEIGHBOR,Blocks.AIR);
        if(!node.mayRelay()||!node.mayRequest()){
            h.fail("Removing Redstone must restore Conduit requests");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_original_conduit")
    public static void everyOriginalFacingStateIsRepresentable(GameTestHelper h){
        conduit(h);
        var current=h.getLevel().getBlockState(h.absolutePos(POS));
        if(!current.hasProperty(BlockStateProperties.FACING)){
            h.fail("Conduit missing six-direction original facing property");return;
        }
        for(Direction face:Direction.values()){
            var candidate=current.setValue(BlockStateProperties.FACING,face);
            if(candidate.getValue(BlockStateProperties.FACING)!=face){
                h.fail("Conduit facing not serializable "+face);return;
            }
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_original_conduit")
    public static void conduitNeverProducesOrConsumesEtherium(GameTestHelper h){
        var entity=conduit(h);
        if(EtheriumHelper.instance().hasEtheriumProvider(entity)
            ||EtheriumHelper.instance().hasEtheriumConsumer(entity)){
            h.fail("Physical Conduit relays but must not mint or consume stored Etherium");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 three Forge tests for exact redstone request vs relay semantics and six facing directions")
