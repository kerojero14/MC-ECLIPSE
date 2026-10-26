#!/usr/bin/env python3
"""Forge GameTests: CP1 Book & Quill -> valid recipe -> altar recipe.
Exercise actual registered SpellRecipeItem and InscriptionTableBlockEntity.
No mock acceptance of in-world multiblock activation is claimed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v072_cp1_runtime_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseFirstSpellPipelineGameTests.java"
if file.exists():raise RuntimeError("v0.72 Forge GameTests already exist")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.EclipseAltarCp1RecipeSteps;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.SpellRecipeItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

import java.util.List;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseFirstSpellPipelineGameTests {
    private static ISpell firstSpell() {
        return ArsMagicaAPI.get().makeSpell(
            SpellStack.of(List.of(AMSpellParts.DIG.get())),
            ShapeGroup.of(List.of(AMSpellParts.PROJECTILE.get())));
    }

    @GameTest(template="empty",batch="eclipse_first_spell")
    public static void inscriptionProducesUsableSpellRecipe(GameTestHelper helper) {
        ISpell spell=firstSpell();
        if(!spell.isValid()){helper.fail("Starter Projectile + Dig is not a valid spell");return;}
        BlockPos pos=helper.absolutePos(new BlockPos(1,2,1));
        var state=AMBlocks.INSCRIPTION_TABLE.get().defaultBlockState()
            .setValue(InscriptionTableBlock.HALF,InscriptionTableBlock.Half.RIGHT);
        var table=new InscriptionTableBlockEntity(pos,state);
        table.onSync(Component.literal("First Spell"),spell);
        ItemStack written=table.saveRecipe(new ItemStack(Items.WRITABLE_BOOK)).orElse(ItemStack.EMPTY);
        if(!written.is(AMItems.SPELL_RECIPE.get()) || written.getCount()!=1){
            helper.fail("Inscription did not produce a single Spell Recipe item");return;
        }
        var api=ArsMagicaAPI.get();
        ISpell decoded=api.getSpellHelper().getSpell(written);
        if(!decoded.isValid() || !decoded.equals(spell)
                || !api.getSpellHelper().getSpellName(written).map(Component::getString)
                        .orElse("").equals("First Spell")){
            helper.fail("Inscription recipe did not keep shape, component and name");return;
        }
        if(SpellRecipeItem.getPageCount(written,helper.makeMockPlayer())<3){
            helper.fail("Server-side recipe page count is invalid");return;
        }
        helper.succeed();
    }

    /** Uses the actual menu/slot override, not merely saveRecipe(). */
    @GameTest(template="empty",batch="eclipse_first_spell")
    public static void normalClickConvertsOneBook(GameTestHelper helper) {
        var level=helper.getLevel();
        BlockPos pos=helper.absolutePos(new BlockPos(1,2,1));
        var state=AMBlocks.INSCRIPTION_TABLE.get().defaultBlockState()
            .setValue(InscriptionTableBlock.HALF,InscriptionTableBlock.Half.RIGHT);
        level.setBlock(pos,state,3);
        if(!(level.getBlockEntity(pos) instanceof InscriptionTableBlockEntity table)){
            helper.fail("Inscription Table block entity did not register");return;
        }
        table.onSync(Component.literal("Normal Click"),firstSpell());
        table.setItem(0,new ItemStack(Items.WRITABLE_BOOK));
        var player=helper.makeMockPlayer();
        var menu=new InscriptionTableMenu(1,player.getInventory(),table);
        ItemStack written=menu.getSlot(0).tryRemove(1,1,player).orElse(ItemStack.EMPTY);
        if(!written.is(AMItems.SPELL_RECIPE.get()) || written.getCount()!=1
            || !table.getItem(0).isEmpty() || table.getSpellRecipe()!=null){
            helper.fail("Normal slot removal failed recipe conversion or duplicated book");return;
        }
        menu.removed(player);
        helper.succeed();
    }

    /** Regression: Forge shift-click uses quickMoveStack rather than tryRemove. */
    @GameTest(template="empty",batch="eclipse_first_spell")
    public static void shiftClickConvertsExactlyOneBook(GameTestHelper helper) {
        var level=helper.getLevel();
        BlockPos pos=helper.absolutePos(new BlockPos(1,2,1));
        var state=AMBlocks.INSCRIPTION_TABLE.get().defaultBlockState()
            .setValue(InscriptionTableBlock.HALF,InscriptionTableBlock.Half.RIGHT);
        level.setBlock(pos,state,3);
        if(!(level.getBlockEntity(pos) instanceof InscriptionTableBlockEntity table)){
            helper.fail("Inscription Table block entity missing");return;
        }
        table.onSync(Component.literal("Shift Click"),firstSpell());
        table.setItem(0,new ItemStack(Items.WRITABLE_BOOK));
        var player=helper.makeMockPlayer();
        var menu=new InscriptionTableMenu(1,player.getInventory(),table);
        ItemStack extracted=menu.quickMoveStack(player,0);
        int written=0, originals=0;
        for(int i=0;i<player.getInventory().getContainerSize();i++){
            ItemStack stack=player.getInventory().getItem(i);
            if(stack.is(AMItems.SPELL_RECIPE.get())) written+=stack.getCount();
            if(stack.is(Items.WRITABLE_BOOK)) originals+=stack.getCount();
        }
        if(!extracted.is(Items.WRITABLE_BOOK) || !table.getItem(0).isEmpty()
                || written!=1 || originals!=0 || table.getSpellRecipe()!=null){
            helper.fail("Shift-click lost or duplicated the written recipe: "+written+"/"+originals);return;
        }
        menu.removed(player);
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_first_spell")
    public static void existingWrittenRecipeCanBeEditedWithoutOverwrite(GameTestHelper helper) {
        var level=helper.getLevel();
        BlockPos pos=helper.absolutePos(new BlockPos(1,2,1));
        var state=AMBlocks.INSCRIPTION_TABLE.get().defaultBlockState()
            .setValue(InscriptionTableBlock.HALF,InscriptionTableBlock.Half.RIGHT);
        level.setBlock(pos,state,3);
        if(!(level.getBlockEntity(pos) instanceof InscriptionTableBlockEntity table)){
            helper.fail("Cannot create Inscription Table BE");return;
        }
        var player=helper.makeMockPlayer();
        var menu=new InscriptionTableMenu(1,player.getInventory(),table);
        ItemStack original=InscriptionTableBlockEntity.makeRecipe(Component.literal("Saved"),firstSpell());
        menu.getSlot(0).set(original);
        if(table.getSpellRecipe()==null || !table.getSpellRecipe().equals(firstSpell())){
            helper.fail("Inserting saved spell recipe did not populate editor");return;
        }
        ItemStack extracted=menu.quickMoveStack(player,0);
        int found=0;
        for(int i=0;i<player.getInventory().getContainerSize();i++)
            if(player.getInventory().getItem(i).is(AMItems.SPELL_RECIPE.get())) found++;
        if(!extracted.is(AMItems.SPELL_RECIPE.get()) || found!=1
            || table.getSpellRecipe()!=null){
            helper.fail("Existing written recipe duplicated or vanished");return;
        }
        menu.removed(player);
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_first_spell")
    public static void altarStepsHaveSingleStartAndFinishWrappers(GameTestHelper helper) {
        ISpell spell=firstSpell();
        var steps=EclipseAltarCp1RecipeSteps.ingredients(spell);
        if(steps==null || steps.size()!=spell.recipe().size()-2
           || steps.size()==0){
            helper.fail("CP1 altar recipe unexpectedly duplicates or omits boundary runes/parchment");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_first_spell")
    public static void blankOrIncompleteBookCannotBecomeRecipe(GameTestHelper helper) {
        BlockPos pos=helper.absolutePos(new BlockPos(1,2,1));
        var state=AMBlocks.INSCRIPTION_TABLE.get().defaultBlockState()
            .setValue(InscriptionTableBlock.HALF,InscriptionTableBlock.Half.RIGHT);
        var table=new InscriptionTableBlockEntity(pos,state);
        ItemStack original=new ItemStack(Items.WRITABLE_BOOK);
        ItemStack saved=table.saveRecipe(original).orElse(ItemStack.EMPTY);
        if(!saved.is(Items.WRITABLE_BOOK) || saved.getCount()!=1){
            helper.fail("Blank inscription consumed or transformed the input book");return;
        }
        ItemStack invalid=new ItemStack(AMItems.SPELL_RECIPE.get());
        if(SpellRecipeItem.getPageCount(invalid,helper.makeMockPlayer())!=0){
            helper.fail("Invalid spell recipe returned readable pages");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_first_spell")
    public static void spellRecipeSurvivesItemSaveAndReload(GameTestHelper helper) {
        ISpell spell=firstSpell();
        ItemStack original=InscriptionTableBlockEntity.makeRecipe(Component.literal("Survival Spell"),spell);
        ItemStack restored=ItemStack.of(original.save(new net.minecraft.nbt.CompoundTag()));
        if(!restored.is(AMItems.SPELL_RECIPE.get())
            || !ArsMagicaAPI.get().getSpellHelper().getSpell(restored).equals(spell)){
            helper.fail("Saving and reloading a written recipe lost its spell payload");return;
        }
        helper.succeed();
    }
}
""",encoding="utf-8")
print("PASS v0.72 adds seven Forge in-world game tests: Inscription Table output, altar wrapper, invalid book, persistence")
