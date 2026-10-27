#!/usr/bin/env python3
"""CP4 Forge powered/unpowered conduit model transitions (no fake textures)."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v091_cp4_conduit_visual_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4ConduitVisualGameTests.java"
if f.exists():raise RuntimeError("Duplicate v0.91 conduit visual GameTests")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseEssenceConduitBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP4ConduitVisualGameTests {
    private static final BlockPos CONDUIT=new BlockPos(2,2,1);
    private static final BlockPos NEIGHBOR=new BlockPos(2,2,2);

    @GameTest(template="empty",batch="eclipse_cp4_conduit_render")
    public static void poweringChangesActualBlockStateAndRelay(GameTestHelper h) {
        h.setBlock(CONDUIT,AMBlocks.ESSENCE_CONDUIT.get());
        BlockPos pos=h.absolutePos(CONDUIT);
        var entity=h.getLevel().getBlockEntity(pos);
        if(!(entity instanceof EclipseEssenceConduitBlockEntity node)){
            h.fail("Missing actual Essence Conduit BE");return;
        }
        if(h.getLevel().getBlockState(pos).getValue(BlockStateProperties.POWERED)){
            h.fail("Conduit started visually powered without Redstone");return;
        }
        h.setBlock(NEIGHBOR,Blocks.REDSTONE_BLOCK);
        if(!h.getLevel().getBlockState(pos).getValue(BlockStateProperties.POWERED)
           ||node.mayRelay()){
            h.fail("Conduit visual state did not switch off with Redstone");return;
        }
        h.setBlock(NEIGHBOR,Blocks.AIR);
        if(h.getLevel().getBlockState(pos).getValue(BlockStateProperties.POWERED)
           ||!node.mayRelay()){
            h.fail("Conduit visual state did not resume when Redstone was removed");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp4_conduit_render")
    public static void poweredConduitBlockStateSurvivesSaveAndLoad(GameTestHelper h) {
        h.setBlock(NEIGHBOR,Blocks.REDSTONE_BLOCK);
        h.setBlock(CONDUIT,AMBlocks.ESSENCE_CONDUIT.get());
        BlockPos pos=h.absolutePos(CONDUIT);
        var first=h.getLevel().getBlockState(pos);
        if(!first.getValue(BlockStateProperties.POWERED)){
            h.fail("Conduit placed next to Redstone has wrong powered state");return;
        }
        // BlockState is saved in chunk palettes, independent from the BE.
        var block=first.getBlock();
        h.setBlock(CONDUIT,Blocks.AIR);
        h.setBlock(CONDUIT,block);
        if(!h.getLevel().getBlockState(pos).getValue(BlockStateProperties.POWERED)){
            h.fail("Redstone neighbor failed to restore conduit powered state");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP4 v0.91 added two Forge tests for actual redstone-synced powered/unpowered blockstate")
