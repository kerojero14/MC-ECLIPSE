#!/usr/bin/env python3
"""v0.67 CP1 Forge GameTests: partial ingredient stacks, precise counts, wrong reagents."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v067_cp1_altar_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseAltarIngredientGameTests.java"
if file.exists():raise RuntimeError("GameTests already exist")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellIngredient;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Runtime contract for the real altar ingredient consumer.
 * Tests the exact ItemEntity search area and incremental count handling.
 * Spell part scripts merely define recipes, they cannot replace this logic.
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseAltarIngredientGameTests {
    private static ItemEntity spawn(GameTestHelper helper,BlockPos absolute,
                                    net.minecraft.world.item.Item item,int count) {
        var entity=new ItemEntity(helper.getLevel(),
                absolute.getX()+0.5d,absolute.getY()-1.5d,absolute.getZ()+0.5d,
                new ItemStack(item,count));
        helper.getLevel().addFreshEntity(entity);
        return entity;
    }

    @GameTest(template="empty",batch="eclipse_original_altar")
    public static void completesAcrossMultipleStacksWithoutDupes(GameTestHelper helper) {
        BlockPos pos=helper.absolutePos(new BlockPos(1,4,1));
        var stage=new IngredientSpellIngredient(Ingredient.of(Items.DIAMOND),3);
        ItemEntity first=spawn(helper,pos,Items.DIAMOND,2);
        ISpellIngredient remaining=stage.consume(helper.getLevel(),pos);
        if(remaining==null || remaining.getCount()!=1 || !first.getItem().isEmpty()){
            helper.fail("Altar failed partial diamond stage after consuming 2 of 3");return;
        }
        ItemEntity last=spawn(helper,pos,Items.DIAMOND,1);
        ISpellIngredient done=remaining.consume(helper.getLevel(),pos);
        if(done!=null || !last.getItem().isEmpty()){
            helper.fail("Altar failed exact final reagent, leaving consumed recipe active");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_original_altar")
    public static void wrongReagentNeverCountsOrConsumes(GameTestHelper helper) {
        BlockPos pos=helper.absolutePos(new BlockPos(1,4,1));
        var stage=new IngredientSpellIngredient(Ingredient.of(Items.DIAMOND),2);
        ItemEntity wrong=spawn(helper,pos,Items.GOLD_INGOT,3);
        ISpellIngredient remaining=stage.consume(helper.getLevel(),pos);
        if(remaining==null || remaining.getCount()!=2
                || wrong.getItem().getCount()!=3){
            helper.fail("Altar consumed a nonmatching reagent or advanced stage");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_original_altar")
    public static void extraMatchingItemsNotConsumed(GameTestHelper helper) {
        BlockPos pos=helper.absolutePos(new BlockPos(1,4,1));
        var stage=new IngredientSpellIngredient(Ingredient.of(Items.DIAMOND),1);
        ItemEntity diamonds=spawn(helper,pos,Items.DIAMOND,4);
        ISpellIngredient remaining=stage.consume(helper.getLevel(),pos);
        if(remaining!=null || diamonds.getItem().getCount()!=3) {
            helper.fail("Altar consumed extra matching inventory resources");return;
        }
        helper.succeed();
    }
}
""",encoding="utf-8")
print("PASS v0.67 3 Forge altar reagent GameTests added")
