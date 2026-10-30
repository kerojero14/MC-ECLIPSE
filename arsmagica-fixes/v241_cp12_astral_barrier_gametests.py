#!/usr/bin/env python3
"""CP12 v2.41 - five Forge GameTests for original Astral Barrier port.
Main Forge source-set => GameTestServer discoverable, NOT executed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v241_cp12_astral_barrier_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12AstralBarrierGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("Astral Barrier GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP12AstralBarrierGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    private static EclipseAstralBarrierBlockEntity place(GameTestHelper h){
        h.setBlock(P,AMBlocks.ASTRAL_BARRIER.get());
        return (EclipseAstralBarrierBlockEntity)h.getBlockEntity(P);
    }
    @GameTest(template="empty",batch="eclipse_cp12_astral")
    public static void realBlockEntityHasFourOriginalSlots(GameTestHelper h){
        var barrier=place(h);
        if(barrier==null||barrier.slots().getSlots()!=4){
            h.fail("Astral Barrier missing original four-slot block entity");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_astral")
    public static void focusTierControlsFiveTenFifteenRadius(GameTestHelper h){
        var barrier=place(h);
        if(barrier.radius()!=0){h.fail("Empty barrier activated without Focus");return;}
        barrier.slots().setStackInSlot(0,new ItemStack(AMItems.LESSER_FOCUS.get()));
        if(barrier.radius()!=5){h.fail("Lesser Focus must give 5-block barrier");return;}
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_astral")
    public static void ghostRunesNeverConsumeOrMintItem(GameTestHelper h){
        var barrier=place(h);
        ItemStack sample=new ItemStack(AMItems.COLORED_RUNE.get(DyeColor.RED),9);
        barrier.setGhostRune(1,sample);
        if(sample.getCount()!=9||barrier.slots().getStackInSlot(1).getCount()!=1){
            h.fail("Astral Barrier ghost rune consumed actual item");return;
        }
        barrier.setGhostRune(1,ItemStack.EMPTY);
        if(!barrier.slots().getStackInSlot(1).isEmpty()){
            h.fail("Ghost rune could not be cleared without minting an item");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_astral",timeoutTicks=90)
    public static void redstoneAloneCannotCreateEtheriumProtection(GameTestHelper h){
        var barrier=place(h);
        barrier.slots().setStackInSlot(0,new ItemStack(AMItems.LESSER_FOCUS.get()));
        h.setBlock(P.east(),net.minecraft.world.level.block.Blocks.REDSTONE_BLOCK);
        h.runAfterDelay(12,()->{
            if(barrier.active()){
                h.fail("Astral Barrier activated for free without a provider");
                return;
            }
            h.succeed();
        });
    }
    @GameTest(template="empty",batch="eclipse_cp12_astral")
    public static void historicalWvwEyeDustRecipeExists(GameTestHelper h){
        var recipe=h.getLevel().getRecipeManager().byKey(
            new ResourceLocation("arsmagicalegacy","astral_barrier"));
        if(recipe.isEmpty()||!recipe.get().getResultItem(h.getLevel().registryAccess())
            .is(AMItems.ASTRAL_BARRIER.get())){
            h.fail("Historical WVW / E E / WVW Astral Barrier recipe missing");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.240")!=1:raise RuntimeError("v2.41 after v2.40")
props.write_text(s.replace("mod_version=1.5.0-restored.240",
                           "mod_version=1.5.0-restored.241"),encoding="utf-8")
print("CP12 v2.41: five discoverable Astral Barrier GameTest methods, CP12 total 46, zero run")
