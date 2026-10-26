#!/usr/bin/env python3
"""Install server-side 1:1 original ingredient Forge GameTests for CP3 batch2."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v078_cp3_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch2GameTests.java"
if f.exists():raise RuntimeError("Duplicate CP3 batch2 tests")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellPart;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.registries.ForgeRegistries;

/** Ten in-world server assertions use loaded SpellDataManager. The test
 * must fail when a datapack changes ANY original ingredient position.
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3OriginalRecipesBatch2GameTests {
    private static void check(GameTestHelper h,ISpellPart part,String...ids) {
        var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
        if(data==null){h.fail("Missing historical recipe datapack "+part);return;}
        var recipe=data.recipe();
        if(recipe==null||recipe.size()!=ids.length) {
            h.fail("Incorrect original recipe length for "+part);return;
        }
        for(int i=0;i<ids.length;i++){
            var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(ids[i]));
            if(item==null || !(recipe.get(i) instanceof IngredientSpellIngredient ingredient)
                    || ingredient.getCount()!=1
                    || !ingredient.ingredient().test(new ItemStack(item))) {
                h.fail("Wrong historical altar stage "+i+" for "+part+": "+ids[i]);return;
            }
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void knockback(GameTestHelper h){check(h,AMSpellParts.KNOCKBACK.get(),
        "arsmagicalegacy:yellow_rune","minecraft:piston");}
    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void randomTeleport(GameTestHelper h){check(h,AMSpellParts.RANDOM_TELEPORT.get(),
        "arsmagicalegacy:black_rune","minecraft:ender_pearl");}
    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void levitation(GameTestHelper h){check(h,AMSpellParts.LEVITATION.get(),
        "arsmagicalegacy:white_rune","arsmagicalegacy:tarma_root");}
    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void lifeTap(GameTestHelper h){check(h,AMSpellParts.LIFE_TAP.get(),
        "arsmagicalegacy:black_rune","arsmagicalegacy:aum");}
    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void harvestPlants(GameTestHelper h){check(h,AMSpellParts.HARVEST.get(),
        "arsmagicalegacy:green_rune","minecraft:shears");}
    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void ignition(GameTestHelper h){check(h,AMSpellParts.IGNITION.get(),
        "arsmagicalegacy:orange_rune","minecraft:flint_and_steel");}
    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void drought(GameTestHelper h){check(h,AMSpellParts.DROUGHT.get(),
        "arsmagicalegacy:orange_rune","minecraft:sand","minecraft:dead_bush");}
    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void telekinesis(GameTestHelper h){check(h,AMSpellParts.TELEKINESIS.get(),
        "arsmagicalegacy:purple_rune","minecraft:sticky_piston","minecraft:chest");}
    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void attract(GameTestHelper h){check(h,AMSpellParts.ATTRACT.get(),
        "arsmagicalegacy:black_rune","minecraft:iron_ingot");}
    @GameTest(template="empty",batch="eclipse_cp3_original_2")
    public static void repel(GameTestHelper h){check(h,AMSpellParts.REPEL.get(),
        "arsmagicalegacy:white_rune","minecraft:water_bucket");}
}
""",encoding="utf-8")
print("PASS 10 Forge runtime datapack recipe GameTests for CP3 original 1.10.2 batch2")
