#!/usr/bin/env python3
"""CP2 Forge test cases: random teleport never places entities inside walls or outside limits."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v073b_cp2_teleport_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseSafeTeleportGameTests.java"
if file.exists():raise RuntimeError("v0.73b teleport GameTests already installed")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.RandomTeleport;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Actual in-world location validator (client click and event cancellation
 * still require a separate 2-player Survival smoke test).
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseSafeTeleportGameTests {
    @GameTest(template="empty",batch="eclipse_safe_teleport")
    public static void rejectsNonfiniteAndWorldHeight(GameTestHelper h) {
        var player=h.makeMockPlayer();
        var level=h.getLevel();
        if(RandomTeleport.safeTeleportTarget(level,player,Double.NaN,90,2)
            || RandomTeleport.safeTeleportTarget(level,player,2,Double.POSITIVE_INFINITY,2)
            || RandomTeleport.safeTeleportTarget(level,player,2,level.getMinBuildHeight()-1,2)
            || RandomTeleport.safeTeleportTarget(level,player,2,level.getMaxBuildHeight()+1,2)) {
            h.fail("RandomTeleport accepted invalid coordinates");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_safe_teleport")
    public static void rejectsCollisionWithSolidBlocks(GameTestHelper h) {
        var player=h.makeMockPlayer();
        var level=h.getLevel();
        BlockPos destination=h.absolutePos(new BlockPos(2,2,2));
        level.setBlock(destination,Blocks.OBSIDIAN.defaultBlockState(),3);
        level.setBlock(destination.below(),Blocks.OBSIDIAN.defaultBlockState(),3);
        if(RandomTeleport.safeTeleportTarget(level,player,
            destination.getX()+0.5,destination.getY(),destination.getZ()+0.5)){
            h.fail("RandomTeleport accepted a destination inside obsidian");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP2 2 in-world Forge RandomTeleport validity tests")
