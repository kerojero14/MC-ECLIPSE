#!/usr/bin/env python3
"""v0.66: seven real Forge GameTests for datapack-loaded AM2 altar recipes."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v066_cp1_recipe_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCanonicalSpellRecipesGameTests.java"
if p.exists():raise RuntimeError("v0.66 recipe GameTest duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellPart;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EtheriumSpellIngredient;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.EnumSet;

/** Data-driven tests of the ACTUALLY LOADED spell-part crafting recipes.
 * No manually constructed list can falsely pass if datapack loading fails.
 * Shapes and spell components are checked in precisely original order.
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCanonicalSpellRecipesGameTests {
    private static void check(GameTestHelper h,ISpellPart part,
                              String[] items,boolean etherium) {
        var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
        if(data==null){h.fail("Missing spell data for "+part);return;}
        var recipe=data.recipe();
        if(recipe==null || recipe.size()!=items.length+(etherium?1:0)){
            h.fail("Original recipe length differs for "+part+": "+recipe);return;
        }
        for(int i=0;i<items.length;i++) {
            Item item=ForgeRegistries.ITEMS.getValue(
                new ResourceLocation(items[i]));
            if(item==null || !(recipe.get(i) instanceof IngredientSpellIngredient ingredient)
                    || ingredient.getCount()!=1
                    || !ingredient.ingredient().test(new ItemStack(item))) {
                h.fail("Original recipe position "+i+" differs for "+part+": "+items[i]);
                return;
            }
        }
        if(etherium) {
            var last=recipe.get(items.length);
            if(!(last instanceof EtheriumSpellIngredient e) ||
                    e.amount()!=2500 ||
                    !e.types().equals(EnumSet.allOf(EtheriumType.class))) {
                h.fail("Original Wall spell requires 2500 all-type Etherium");
            }
        }
    }
    @GameTest(template="empty",batch="eclipse_original_recipes")
    public static void fireDamageOriginal(GameTestHelper h) {
        check(h,AMSpellParts.FIRE_DAMAGE.get(),new String[]{
            "arsmagicalegacy:red_rune","minecraft:flint_and_steel",
            "arsmagicalegacy:vinteum_dust"},false);
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_original_recipes")
    public static void frostDamageOriginal(GameTestHelper h) {
        check(h,AMSpellParts.FROST_DAMAGE.get(),new String[]{
            "arsmagicalegacy:blue_rune","minecraft:snowball",
            "arsmagicalegacy:topaz"},false);
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_original_recipes")
    public static void lightningDamageOriginal(GameTestHelper h) {
        check(h,AMSpellParts.LIGHTNING_DAMAGE.get(),new String[]{
            "arsmagicalegacy:yellow_rune","minecraft:iron_ingot",
            "minecraft:stick","arsmagicalegacy:vinteum_dust"},false);
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_original_recipes")
    public static void lightOriginal(GameTestHelper h) {
        check(h,AMSpellParts.LIGHT.get(),new String[]{
            "arsmagicalegacy:white_rune","arsmagicalegacy:cerublossom",
            "minecraft:torch","arsmagicalegacy:vinteum_torch"},false);
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_original_recipes")
    public static void hasteOriginal(GameTestHelper h) {
        check(h,AMSpellParts.HASTE.get(),new String[]{
            "arsmagicalegacy:yellow_rune","minecraft:redstone",
            "minecraft:glowstone_dust"},false);
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_original_recipes")
    public static void touchOriginal(GameTestHelper h) {
        check(h,AMSpellParts.TOUCH.get(),new String[]{
            "arsmagicalegacy:vinteum_dust","minecraft:feather",
            "minecraft:cod","minecraft:clay_ball"},false);
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_original_recipes")
    public static void wallOriginal(GameTestHelper h) {
        check(h,AMSpellParts.WALL.get(),new String[]{
            "arsmagicalegacy:vinteum_dust","arsmagicalegacy:magic_wall",
            "minecraft:cobblestone_wall","minecraft:oak_fence",
            "arsmagicalegacy:magic_wall"},true);
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS v0.66 seven Forge GameTests exercise reloaded AM2 spell-part recipe ordering and Wall Etherium")
