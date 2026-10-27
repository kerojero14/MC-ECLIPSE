#!/usr/bin/env python3
"""CP5 Forge GameTests for the first REAL machine and all Core tiers.

Uses registered Forge BE, historical original recipe map and genuine
Obelisk Etherium. A 400-operation direct serverTick loop proves EXACT
5000 Etherium conservation without changing vanilla world time.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v098d_cp5_refiner_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP5EssenceRefinerGameTests.java"
if file.exists():raise RuntimeError("CP5 Essence Refiner GameTests already installed")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerRecipes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.SimpleEtheriumProvider;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionUtils;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP5EssenceRefinerGameTests {
    private static final BlockPos REF=new BlockPos(1,2,1);
    private static final BlockPos SOURCE=new BlockPos(3,2,1);
    private static EclipseEssenceRefinerBlockEntity machine(GameTestHelper h){
        h.setBlock(REF,AMBlocks.ESSENCE_REFINER.get());
        var block=h.getLevel().getBlockEntity(h.absolutePos(REF));
        if(!(block instanceof EclipseEssenceRefinerBlockEntity ref))
            throw new AssertionError("The Forge Essence Refiner lacks its BlockEntity");
        return ref;
    }
    private static SimpleEtheriumProvider source(GameTestHelper h){
        h.setBlock(SOURCE,AMBlocks.OBELISK.get());
        var actual=EtheriumHelper.instance().getEtheriumProvider(
            h.getLevel(),h.absolutePos(SOURCE)).resolve().orElseThrow();
        if(!(actual instanceof SimpleEtheriumProvider power))
            throw new AssertionError("Missing real NEUTRAL Obelisk Etherium source");
        return power;
    }
    private static ItemStack affinity(String id){
        return ArsMagicaAPI.get().getAffinityHelper().getEssenceForAffinity(
            new ResourceLocation("arsmagicalegacy",id));
    }
    private static void setBase(EclipseEssenceRefinerBlockEntity be){
        be.setItem(0,affinity("air"));
        be.setItem(1,affinity("water"));
        be.setItem(2,new ItemStack(AMItems.ARCANE_ASH.get()));
        be.setItem(3,affinity("fire"));
        be.setItem(4,affinity("earth"));
    }

    @GameTest(template="empty",batch="eclipse_cp5_refiner")
    public static void originalTwentyFiveRecipesAllPresent(GameTestHelper h){
        var list=EclipseEssenceRefinerRecipes.ORIGINAL;
        if(list.size()!=25 ||list.stream().anyMatch(r->r.ingredients().length!=5)){
            h.fail("Expected 25 ordered original machine recipes, each with five inputs");return;
        }
        if(!list.get(19).output().equals("core:base")
           ||!list.get(20).output().equals("core:high")
           ||!list.get(21).output().equals("core:pure")
           ||!list.get(22).output().equals("core:pure")
           ||!list.get(23).output().equals("crystal:deficit")
           ||!list.get(24).output().equals("crystal:deficit")){
            h.fail("Original Base/High/Pure Core or deficit crystal progression broken");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp5_refiner")
    public static void baseEssenceCoreCraftCostsExactlyFiveThousandEtherium(GameTestHelper h){
        var ref=machine(h);
        var obelisk=source(h);
        obelisk.set(6000);
        setBase(ref);
        ref.bindProvider(h.absolutePos(SOURCE));
        if(ref.getBoundProviders().size()!=1){
            h.fail("Crystal Wrench did not link the machine to Obelisk");return;
        }
        for(int i=0;i<400;i++)
            EclipseEssenceRefinerBlockEntity.serverTick(h.getLevel(),
                h.absolutePos(REF),h.getLevel().getBlockState(h.absolutePos(REF)),ref);
        if(ref.progress()!=0
           ||!ref.getItem(5).is(AMItems.BASE_ESSENCE_CORE.get())
           ||ref.getItem(5).getCount()!=1
           ||obelisk.getAmount()!=1000){
            h.fail("Base Essence Core duplicated, lost output or Etherium debit != 5000");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp5_refiner")
    public static void highAndPureCoreUseOriginalFiveInputSets(GameTestHelper h){
        var ref=machine(h);
        ref.setItem(0,affinity("lightning"));
        ref.setItem(1,affinity("ice"));
        ref.setItem(2,new ItemStack(AMItems.ARCANE_ASH.get()));
        ref.setItem(3,affinity("nature"));
        ref.setItem(4,affinity("arcane"));
        var high=EclipseEssenceRefinerRecipes.find(ref);
        if(high==null||!EclipseEssenceRefinerRecipes.output(high).is(AMItems.HIGH_ESSENCE_CORE.get())){
            h.fail("Original High Essence Core recipe missing");return;
        }
        ref.setItem(0,new ItemStack(AMItems.HIGH_ESSENCE_CORE.get()));
        ref.setItem(1,affinity("life"));
        ref.setItem(2,new ItemStack(Items.DIAMOND));
        ref.setItem(3,affinity("ender"));
        ref.setItem(4,new ItemStack(AMItems.BASE_ESSENCE_CORE.get()));
        var pure=EclipseEssenceRefinerRecipes.find(ref);
        if(pure==null||!EclipseEssenceRefinerRecipes.output(pure).is(AMItems.PURE_ESSENCE_CORE.get())){
            h.fail("Original Pure Essence Core recipe missing");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp5_refiner")
    public static void noPowerMeansNoProgressAndNoFreeItem(GameTestHelper h){
        var ref=machine(h);
        setBase(ref);
        for(int i=0;i<450;i++)
            EclipseEssenceRefinerBlockEntity.serverTick(h.getLevel(),
               h.absolutePos(REF),h.getLevel().getBlockState(h.absolutePos(REF)),ref);
        if(ref.progress()!=0||!ref.getItem(5).isEmpty()){
            h.fail("Machine minted an Essence Core without paid power");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp5_refiner")
    public static void saveAndReloadPreservesPartialPaidCraft(GameTestHelper h){
        var ref=machine(h);
        var obelisk=source(h);
        obelisk.set(5500);
        setBase(ref);
        ref.bindProvider(h.absolutePos(SOURCE));
        for(int i=0;i<120;i++)
            EclipseEssenceRefinerBlockEntity.serverTick(h.getLevel(),
                h.absolutePos(REF),h.getLevel().getBlockState(h.absolutePos(REF)),ref);
        int progress=ref.progress(),balance=obelisk.getAmount();
        var nbt=ref.saveWithFullMetadata();
        var loaded=new EclipseEssenceRefinerBlockEntity(
            h.absolutePos(REF),h.getLevel().getBlockState(h.absolutePos(REF)));
        loaded.load(nbt);
        if(progress!=120 ||balance!=4000
           ||loaded.progress()!=120
           ||loaded.getBoundPositions().size()!=1
           ||!loaded.getItem(0).is(AMItems.AFFINITY_ESSENCE.get())){
            h.fail("Server restart discarded partial paid progress or source links");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp5_refiner")
    public static void fullOutputNeverAcceptsOrOverwritesAnotherRecipe(GameTestHelper h){
        var ref=machine(h);
        var obelisk=source(h);
        obelisk.set(6500);
        setBase(ref);
        ref.setItem(5,new ItemStack(AMItems.HIGH_ESSENCE_CORE.get()));
        ref.bindProvider(h.absolutePos(SOURCE));
        for(int i=0;i<450;i++)
            EclipseEssenceRefinerBlockEntity.serverTick(h.getLevel(),
                h.absolutePos(REF),h.getLevel().getBlockState(h.absolutePos(REF)),ref);
        if(!ref.getItem(5).is(AMItems.HIGH_ESSENCE_CORE.get())
            ||ref.getItem(5).getCount()!=1 ||ref.progress()!=0||obelisk.getAmount()!=6500){
            h.fail("Refiner spent energy or overwrote blocked output");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp5_refiner")
    public static void potionRecipeRequiresWaterNotAnyPotion(GameTestHelper h){
        var ref=machine(h);
        ref.setItem(0,PotionUtils.setPotion(new ItemStack(Items.POTION),Potions.WATER));
        ref.setItem(1,new ItemStack(AMItems.WAKEBLOOM.get()));
        ref.setItem(2,new ItemStack(AMItems.ARCANE_ASH.get()));
        ref.setItem(3,new ItemStack(AMItems.WAKEBLOOM.get()));
        ref.setItem(4,PotionUtils.setPotion(new ItemStack(Items.POTION),Potions.WATER));
        var valid=EclipseEssenceRefinerRecipes.find(ref);
        if(valid==null||!valid.output().equals("affinity:water")){
            h.fail("Original default-meta water potion recipe unavailable");return;
        }
        ref.setItem(0,PotionUtils.setPotion(new ItemStack(Items.POTION),Potions.POISON));
        if(EclipseEssenceRefinerRecipes.find(ref)!=null){
            h.fail("Refiner accepted a poison potion instead of original water potion");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP5 v0.98 authored seven real Forge GameTests for original 25 recipes, power conservation, Core tiers, NBT, blocked output and potion specificity")
