#!/usr/bin/env python3
"""CP12 v2.24 – five actual Forge GameTest definitions for Everstone
and a static source gate. Defined != run; no Forge runtime available here.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v224_cp12_everstone_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12EverstoneGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP12 Everstone GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Regression tests exercise block state, persistent facade, redstone
 * activation across 26-neighbor connectivity, and delayed repair.
 * These are GameTest *definitions*, not proof of their execution.
 */
@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP12EverstoneGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    private static final BlockPos Q=new BlockPos(3,3,3);
    private static void place(GameTestHelper h,BlockPos pos){
        h.getLevel().setBlock(h.absolutePos(pos),
            AMBlocks.EVERSTONE.get().defaultBlockState(),3);
    }
    private static EclipseEverstoneBlockEntity be(GameTestHelper h,BlockPos pos){
        return (EclipseEverstoneBlockEntity)h.getLevel().getBlockEntity(h.absolutePos(pos));
    }
    @GameTest(template="empty",batch="eclipse_cp12_everstone")
    public static void registeredSolidByDefault(GameTestHelper h){
        place(h,P);
        if(be(h,P)==null||!h.getLevel().getBlockState(h.absolutePos(P))
            .getValue(EclipseEverstoneBlock.SOLID)){
            h.fail("Everstone missing BE or starts without collision");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_everstone")
    public static void facadeSurvivesSaveLoadWithoutLevel(GameTestHelper h){
        place(h,P);
        var original=be(h,P);
        original.setFacade(Blocks.OAK_PLANKS.defaultBlockState());
        CompoundTag stored=original.saveWithoutMetadata();
        var restored=new EclipseEverstoneBlockEntity(h.absolutePos(P),
            AMBlocks.EVERSTONE.get().defaultBlockState());
        restored.load(stored); // Simulate vanilla load before BE.setLevel.
        restored.setLevel(h.getLevel());
        restored.onLoad();
        if(restored.facade()==null||!restored.facade().is(Blocks.OAK_PLANKS)){
            h.fail("Everstone facade lost on chunk/world reload");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_everstone",timeoutTicks=80)
    public static void redstonePhasesDirectBlock(GameTestHelper h){
        place(h,P);
        h.getLevel().setBlock(h.absolutePos(P.east()),
            Blocks.REDSTONE_BLOCK.defaultBlockState(),3);
        h.runAfterDelay(8,()->{
            var state=h.getLevel().getBlockState(h.absolutePos(P));
            if(state.getValue(EclipseEverstoneBlock.SOLID)
                ||be(h,P).reconstructTimer()==0){
                h.fail("Powered Everstone did not phase out");
                return;
            }
            h.succeed();
        });
    }

    @GameTest(template="empty",batch="eclipse_cp12_everstone",timeoutTicks=80)
    public static void poweredDiagonalNetworkAlsoPhases(GameTestHelper h){
        place(h,P);place(h,Q); // +1,+1,+1 is a historically linked neighbor.
        h.getLevel().setBlock(h.absolutePos(P.west()),
            Blocks.REDSTONE_BLOCK.defaultBlockState(),3);
        h.runAfterDelay(12,()->{
            if(be(h,Q)==null||!be(h,Q).poweredFromEverstone()
                ||h.getLevel().getBlockState(h.absolutePos(Q))
                    .getValue(EclipseEverstoneBlock.SOLID)){
                h.fail("Diagonal neighbor Everstone not phased by network");
                return;
            }
            h.succeed();
        });
    }

    @GameTest(template="empty",batch="eclipse_cp12_everstone",timeoutTicks=180)
    public static void solidCollisionReturnsAfterPowerCut(GameTestHelper h){
        place(h,P);
        h.getLevel().setBlock(h.absolutePos(P.east()),
            Blocks.REDSTONE_BLOCK.defaultBlockState(),3);
        h.runAfterDelay(10,()->{
            h.getLevel().setBlock(h.absolutePos(P.east()),
                Blocks.AIR.defaultBlockState(),3);
        });
        h.runAfterDelay(135,()->{
            if(!h.getLevel().getBlockState(h.absolutePos(P))
                  .getValue(EclipseEverstoneBlock.SOLID)){
                h.fail("Everstone did not reconstruct after redstone loss");
                return;
            }
            h.succeed();
        });
    }
}
""",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.223")!=1:raise RuntimeError("CP12 v2.24 follows v2.23")
props.write_text(s.replace("mod_version=1.5.0-restored.223",
                           "mod_version=1.5.0-restored.224"),encoding="utf-8")
print("CP12 v2.24: five Everstone Forge GameTests defined, total CP12=16; NONE executed.")
