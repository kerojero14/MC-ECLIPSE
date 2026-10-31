#!/usr/bin/env python3
"""CP6 v1.12 Forge GameTests: original free light lifecycle and safe cleanup.
These are test source definitions; CI runner quota currently prevents execution.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v112b_cp6_base_operator_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
out=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6BaseHabitatGameTests.java"
if out.exists():
    raise RuntimeError("Refusing to overwrite existing CP6 base habitat tests")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerOperators;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerExtraOperators;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP6BaseHabitatGameTests {
    private static final BlockPos ORIGIN=new BlockPos(1,2,1);

    @GameTest(template="empty",batch="eclipse_cp6_base_habitat")
    public static void originalLightWorksWithZeroPower(GameTestHelper h){
        BlockPos absolute=h.absolutePos(ORIGIN);
        h.setBlock(ORIGIN.above(),Blocks.AIR);
        CompoundTag state=new CompoundTag();
        if(EclipseFlickerExtraOperators.originalOperationCost(1)!=0
           ||!EclipseFlickerOperators.tickLight(h.getLevel(),absolute,state)
           ||!h.getLevel().getBlockState(absolute.above()).is(Blocks.LIGHT)
           ||!state.getBoolean("eclipse_flicker_has_light")){
            h.fail("Light is a zero-Etherium operator and must save the placed light position");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_base_habitat")
    public static void freeLightCannotReplaceOccupiedBlock(GameTestHelper h){
        BlockPos absolute=h.absolutePos(ORIGIN);
        h.setBlock(ORIGIN.above(),Blocks.STONE);
        CompoundTag state=new CompoundTag();
        if(EclipseFlickerOperators.tickLight(h.getLevel(),absolute,state)
           ||!h.getLevel().getBlockState(absolute.above()).is(Blocks.STONE)
           ||state.getBoolean("eclipse_flicker_has_light")){
            h.fail("Flicker Light overwrote existing block or recorded phantom light");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_base_habitat")
    public static void lightCleanupNeverDeletesForeignReplacement(GameTestHelper h){
        BlockPos absolute=h.absolutePos(ORIGIN);
        h.setBlock(ORIGIN.above(),Blocks.AIR);
        CompoundTag state=new CompoundTag();
        if(!EclipseFlickerOperators.tickLight(h.getLevel(),absolute,state)){
            h.fail("Expected original free light placement");return;
        }
        h.setBlock(ORIGIN.above(),Blocks.STONE);
        EclipseFlickerOperators.clearLight(h.getLevel(),state);
        if(!h.getLevel().getBlockState(absolute.above()).is(Blocks.STONE)
           ||state.getBoolean("eclipse_flicker_has_light")){
            h.fail("Light removal deleted a foreign block or retained stale NBT");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_base_habitat")
    public static void lightCleanupClearsOwnSourceBlock(GameTestHelper h){
        BlockPos absolute=h.absolutePos(ORIGIN);
        h.setBlock(ORIGIN.above(),Blocks.AIR);
        CompoundTag state=new CompoundTag();
        if(!EclipseFlickerOperators.tickLight(h.getLevel(),absolute,state)){
            h.fail("Expected placed light");return;
        }
        EclipseFlickerOperators.clearLight(h.getLevel(),state);
        if(!h.getLevel().getBlockState(absolute.above()).isAir()
           ||state.getBoolean("eclipse_flicker_has_light")){
            h.fail("Free light should clean up its own source block and NBT");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("CP6 v1.12: four Java Forge GameTest methods generated (not executed)")
