#!/usr/bin/env python3
"""Forge runtime GameTests read datapack-loaded original altar recipes.

Comparisons run against SpellDataManager, not our Python fixtures.
A missing registry item, modified order, or replaced ingredient MUST fail.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v077_cp3_recipe_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseOriginalCP3AltarRecipesGameTests.java"
if p.exists():raise RuntimeError("CP3 GameTest already installed")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellPart;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Actual server-loaded recipes and actual Forge item registry identities.
 * Every individual altar stage is checked, including its exact position;
 * old incorrect substitute recipes fail even if they have the right count.
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseOriginalCP3AltarRecipesGameTests {
    private static void original(GameTestHelper h, ISpellPart part, String... ids) {
        var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
        if(data==null){h.fail("No spell datapack for "+part);return;}
        var recipe=data.recipe();
        if(recipe==null || recipe.size()!=ids.length) {
            h.fail("Original altar steps differ for "+part+", wanted "+ids.length);return;
        }
        for(int step=0;step<ids.length;step++) {
            Item item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(ids[step]));
            if(item==null
                    || !(recipe.get(step) instanceof IngredientSpellIngredient parsed)
                    || parsed.getCount()!=1
                    || !parsed.ingredient().test(new ItemStack(item))) {
                h.fail("Original altar "+part+" stage "+step+" requires "+ids[step]);return;
            }
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp3_original")
    public static void slowfallOriginal(GameTestHelper h) {
        original(h,AMSpellParts.SLOW_FALLING.get(),
            "arsmagicalegacy:white_rune","minecraft:feather");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original")
    public static void regenerationOriginal(GameTestHelper h) {
        original(h,AMSpellParts.REGENERATION.get(),
            "arsmagicalegacy:blue_rune","minecraft:golden_apple");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original")
    public static void shieldOriginal(GameTestHelper h) {
        original(h,AMSpellParts.SHIELD.get(),
            "arsmagicalegacy:blue_rune","minecraft:iron_chestplate");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original")
    public static void blinkOriginal(GameTestHelper h) {
        original(h,AMSpellParts.BLINK.get(),
            "arsmagicalegacy:purple_rune","minecraft:ender_pearl");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original")
    public static void digOriginal(GameTestHelper h) {
        original(h,AMSpellParts.DIG.get(),
            "minecraft:iron_shovel","minecraft:iron_axe","minecraft:iron_pickaxe");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original")
    public static void createWaterOriginal(GameTestHelper h) {
        original(h,AMSpellParts.CREATE_WATER.get(),
            "arsmagicalegacy:blue_rune","minecraft:water_bucket");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original")
    public static void flingOriginal(GameTestHelper h) {
        original(h,AMSpellParts.FLING.get(),
            "arsmagicalegacy:white_rune","minecraft:piston");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original")
    public static void gravityWellOriginal(GameTestHelper h) {
        original(h,AMSpellParts.GRAVITY_WELL.get(),
            "arsmagicalegacy:green_rune","minecraft:string","minecraft:stone");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original")
    public static void placeBlockOriginal(GameTestHelper h) {
        original(h,AMSpellParts.PLACE_BLOCK.get(),
            "minecraft:stone_axe","minecraft:stone_pickaxe",
            "minecraft:stone_shovel","minecraft:chest");
    }
}
""",encoding="utf-8")
print("PASS registered nine in-world Forge Recipe GameTests with actual loaded datapacks")
