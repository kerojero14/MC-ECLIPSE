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
print("PASS v0.72 adds four Forge in-world game tests: Inscription Table output, altar wrapper, invalid book, persistence")
