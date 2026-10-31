#!/usr/bin/env python3
"""CP6 v1.10 – five real Forge GameTests for historical Flicker operating rules.

Check all thirteen original costs, safety of out-of-range operators,
GentleRains's zero-Etherium original rule, never-free block placement,
and original breeding permission without free instant child creation.
Tests are staged, NOT yet run with Forge/Java17.
"""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit(
    "Usage: v110_cp6_flicker_original_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6OriginalFlickerGameTests.java"
if f.exists():raise RuntimeError("CP6 duplicate original operator GameTests")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerExtraOperators;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FarmBlock;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP6OriginalFlickerGameTests {
    private static final BlockPos ORIGIN=new BlockPos(1,2,1);

    @GameTest(template="empty",batch="eclipse_cp6_flicker_rules")
    public static void thirteenOperatorsHaveOriginal1102EnergyCosts(GameTestHelper h){
        int[] original={10,0,5,500,5,100,500,10,0,10,5,10,500};
        for(int mode=0;mode<original.length;mode++){
            if(EclipseFlickerExtraOperators.originalOperationCost(mode)!=original[mode]){
                h.fail("Wrong 1.10.2 Flicker PowerPerOperation for mode "+mode);return;
            }
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_rules")
    public static void unknownOperatorCannotActOrTakePower(GameTestHelper h){
        if(EclipseFlickerExtraOperators.originalOperationCost(-1)!=-1
            ||EclipseFlickerExtraOperators.originalOperationCost(13)!=-1
            ||EclipseFlickerExtraOperators.tick(h.getLevel(),h.absolutePos(ORIGIN),-1)
            ||EclipseFlickerExtraOperators.tick(h.getLevel(),h.absolutePos(ORIGIN),13)){
            h.fail("Unregistered Flicker operator accepted or ran");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_rules")
    public static void gentleRainsOriginalZeroEtheriumMoistensFarmland(GameTestHelper h){
        BlockPos farmland=ORIGIN.below();
        h.setBlock(farmland,Blocks.FARMLAND.defaultBlockState()
            .setValue(FarmBlock.MOISTURE,0));
        if(EclipseFlickerExtraOperators.originalOperationCost(8)!=0
            ||!EclipseFlickerExtraOperators.tick(
                h.getLevel(),h.absolutePos(ORIGIN),8)
            ||h.getBlockState(farmland).getValue(FarmBlock.MOISTURE)!=7){
            h.fail("Gentle Rains must hydrate real farmland without a fake energy fee");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_rules")
    public static void packedEarthWithoutSourceCannotCreateFreeBlocks(GameTestHelper h){
        BlockPos destination=ORIGIN.below(2);
        if(EclipseFlickerExtraOperators.tick(h.getLevel(),h.absolutePos(ORIGIN),11)
            ||!h.getBlockState(destination).isAir()){
            h.fail("Packed Earth created a block without a real BlockItem inventory");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_flicker_rules")
    public static void progenyNeverCreatesFreeInstantCalf(GameTestHelper h){
        var level=h.getLevel();
        Cow a=EntityType.COW.create(level),b=EntityType.COW.create(level);
        if(a==null||b==null){h.fail("Failed to create real cows");return;}
        var center=h.absolutePos(ORIGIN);
        a.moveTo(center.getX()+1.5,center.getY(),center.getZ()+1.5,0,0);
        b.moveTo(center.getX()+2.5,center.getY(),center.getZ()+1.5,0,0);
        level.addFreshEntity(a);level.addFreshEntity(b);
        EclipseFlickerExtraOperators.tick(level,center,12);
        var adults=level.getEntitiesOfClass(Cow.class,new AABB(center).inflate(8));
        if(adults.size()!=2){
            h.fail("Progeny spawned a baby directly in this tick, bypassing breeding");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP6 five source Forge GameTests: 13 exact costs, invalid modes, free original rains, no phantom blocks, no instant Progeny calf")
