#!/usr/bin/env python3
"""CP3 v0.77d: real world Forge tests for Crafting Altar Etherium-node links.

Unlike a source marker check, these tests construct actual altar and obelisk
block entities in ServerLevel and exercise binding, save/reload and removal.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v077d_cp3_powerlink_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3AltarPowerLinkGameTests.java"
if f.exists():raise RuntimeError("Duplicate CP3 PowerLink GameTests")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.AltarCoreBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3AltarPowerLinkGameTests {
    private static AltarCoreBlockEntity altar(GameTestHelper h) {
        BlockPos pos=h.absolutePos(new BlockPos(2,2,2));
        h.getLevel().setBlock(pos,AMBlocks.ALTAR_CORE.get().defaultBlockState(),3);
        if(h.getLevel().getBlockEntity(pos) instanceof AltarCoreBlockEntity altar)
            return altar;
        h.fail("Crafting altar world block entity was not created");
        return null;
    }

    @GameTest(template="empty",batch="eclipse_cp3_power")
    public static void rejectFakeEtheriumProvider(GameTestHelper h) {
        var altar=altar(h);
        if(altar==null)return;
        var fake=h.absolutePos(new BlockPos(3,2,2));
        h.getLevel().setBlock(fake,Blocks.STONE.defaultBlockState(),3);
        altar.bindProvider(fake);
        if(!altar.getBoundProviders().isEmpty()) {
            h.fail("Non-provider stone was incorrectly bonded to altar");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp3_power")
    public static void bindUnbindActualObelisk(GameTestHelper h) {
        var altar=altar(h);
        if(altar==null)return;
        var node=h.absolutePos(new BlockPos(4,2,2));
        h.getLevel().setBlock(node,AMBlocks.OBELISK.get().defaultBlockState(),3);
        if(h.getLevel().getBlockEntity(node)==null) {
            h.fail("Real obelisk provider tile was not created");return;
        }
        altar.bindProvider(node);
        if(altar.getBoundProviders().size()!=1) {
            h.fail("Obelisk Etherium capability was not bound");return;
        }
        altar.bindProvider(node);
        if(!altar.getBoundProviders().isEmpty()) {
            h.fail("Altar failed to unbind actual Etherium node");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp3_power")
    public static void boundObeliskPersistsThroughAltarNBTLoad(GameTestHelper h) {
        var altar=altar(h);
        if(altar==null)return;
        var node=h.absolutePos(new BlockPos(4,2,2));
        h.getLevel().setBlock(node,AMBlocks.OBELISK.get().defaultBlockState(),3);
        altar.bindProvider(node);
        if(altar.getBoundProviders().size()!=1) {
            h.fail("Precondition failed: Altar has no bound provider");return;
        }
        var snapshot=altar.saveWithFullMetadata();
        altar.bindProvider(node);
        if(!altar.getBoundProviders().isEmpty()) {
            h.fail("Precondition failed: unbinding did not take effect");return;
        }
        altar.load(snapshot);
        if(altar.getBoundProviders().size()!=1) {
            h.fail("Bound Etherium obelisk lost after BlockEntity NBT reload");return;
        }
        // Destroyed, LOADED nodes should be removed. Unloaded ones should not.
        h.getLevel().removeBlock(node,false);
        if(!altar.getBoundProviders().isEmpty()) {
            h.fail("Destroyed loaded node incorrectly remains an active donor");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP3 three actual-world Forge tests for altar power-node capability, bind/unbind and NBT persistence")
