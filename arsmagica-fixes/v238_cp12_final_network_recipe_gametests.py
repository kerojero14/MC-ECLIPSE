#!/usr/bin/env python3
"""CP12 v2.38 – Forge GameTest regressions for original Everstone 180
repair ticks, CP4 routed Slipstream, and original type-specific NBT
marker crafting recipe outputs. Source-only until executed on Forge.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v238_cp12_final_network_recipe_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12FinalNetworkRecipeGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP12 final network GameTests already staged")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.slipstream.EclipseSlipstreamGeneratorBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP12FinalNetworkRecipeGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);

    @GameTest(template="empty",batch="eclipse_cp12_final")
    public static void everstone180IsOriginalConfigurationDefault(GameTestHelper h){
        if(EclipseEverstoneBlockEntity.RECONSTRUCT_TICKS!=180){
            h.fail("Original 1.10.2 EverstoneRepairRate default is 180, not 100");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_final")
    public static void slipstreamUsesRealCP4GraphAndNoFreePower(GameTestHelper h){
        h.setBlock(P,AMBlocks.SLIPSTREAM_GENERATOR.get());
        var be=(EclipseSlipstreamGeneratorBlockEntity)h.getBlockEntity(P);
        if(be==null||EclipseSlipstreamGeneratorBlockEntity.POWER_SEARCH_RADIUS<20
           ||be.fractionalFuel()!=0d||!be.cachedNetworkSources().isEmpty()){
            h.fail("Slipstream fabricated a power source or lost CP4 graph integration");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_final")
    public static void loadedWorldPathfinderRejectsMissingConduits(GameTestHelper h){
        BlockPos from=h.absolutePos(P);
        BlockPos far=h.absolutePos(P.offset(0,0,25));
        var route=EclipsePowerNodePathfinder.weightedRoute(h.getLevel(),from,far);
        if(route!=null){
            h.fail("Physical CP4 power graph traversed 25 blocks of air");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_final")
    public static void allNineCrystalMarkerCraftingOutputsRetainSubtype(GameTestHelper h){
        for(int type=0;type<9;type++){
            ResourceLocation key=new ResourceLocation("arsmagicalegacy",
                "crystal_marker_"+type);
            var recipe=h.getLevel().getRecipeManager().byKey(key);
            if(recipe.isEmpty()){
                h.fail("Missing original Crystal Marker crafting recipe "+type);
                return;
            }
            ItemStack product=recipe.get().getResultItem(h.getLevel().registryAccess());
            if(product.isEmpty()||product.getTag()==null
                ||product.getTag().getInt("cp12MarkerType")!=type){
                h.fail("Crystal Marker "+type+" crafting output lost NBT variant");
                return;
            }
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_final")
    public static void allSixTierTwoConversionRecipesPresent(GameTestHelper h){
        int found=0;
        for(int src:new int[]{2,4,3})
        for(int dest:new int[]{2,4,3}){
            if(src==dest)continue;
            if(h.getLevel().getRecipeManager().byKey(new ResourceLocation(
                "arsmagicalegacy","crystal_marker_"+src+"_to_"+dest)).isPresent())
                found++;
        }
        if(found!=6){
            h.fail("Six historical tier-two dye conversions are missing");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.237")!=1:
    raise RuntimeError("v2.38 requires v2.37")
props.write_text(s.replace("mod_version=1.5.0-restored.237",
                           "mod_version=1.5.0-restored.238"),encoding="utf-8")
print("CP12 v2.38: 5 final Forge GameTests registered; 41 CP12 GameTests defined, none run")
