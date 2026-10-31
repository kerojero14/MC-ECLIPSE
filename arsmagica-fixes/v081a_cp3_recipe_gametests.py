#!/usr/bin/env python3
"""Forge GameTests for the three v0.81a original ordered altar recipes."""
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit("Usage: v081a_cp3_recipe_gametests.py arsmagica-upstream")
root = Path(sys.argv[1])
target = (root / "src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/"
          "EclipseCP3OriginalRecipesBatch5GameTests.java")
if target.exists():
    raise RuntimeError("Duplicate v0.81a original recipe GameTest class")
target.parent.mkdir(parents=True, exist_ok=True)
source = """package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Server-loaded spell-part data, every historical stage in exact order. */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3OriginalRecipesBatch5GameTests {
    private static void check(GameTestHelper helper,String id,String...ids) {
        var part=ArsMagicaAPI.get().getSpellPartRegistry()
            .getValue(new ResourceLocation("arsmagicalegacy",id));
        if(part==null){helper.fail("Unregistered historical part "+id);return;}
        var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
        if(data==null||data.recipe()==null||data.recipe().size()!=ids.length){
            helper.fail("Missing historical recipe or wrong number of stages "+id);return;
        }
        for(int i=0;i<ids.length;i++){
            var expected=ForgeRegistries.ITEMS.getValue(new ResourceLocation(ids[i]));
            if(expected==null
                || !(data.recipe().get(i) instanceof IngredientSpellIngredient stage)
                || stage.getCount()!=1 || !stage.ingredient().test(new ItemStack(expected))
                || stage.ingredient().test(new ItemStack(Items.BEDROCK))
                || (ids.length>1 && !ids[i].equals(ids[(i+1)%ids.length])
                    && stage.ingredient().test(new ItemStack(ForgeRegistries.ITEMS.getValue(
                        new ResourceLocation(ids[(i+1)%ids.length])))))) {
                helper.fail("Incorrect original recipe item for "+id+" stage "+i+": "+ids[i]);
                return;
            }
        }
        helper.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp3_original_5")
    public static void accelerate(GameTestHelper h) {
        check(h,"accelerate","arsmagicalegacy:yellow_rune",
            "minecraft:leather_boots","minecraft:redstone");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original_5")
    public static void freeze(GameTestHelper h) {
        check(h,"freeze","arsmagicalegacy:blue_rune","minecraft:snow_block");
    }
    @GameTest(template="empty",batch="eclipse_cp3_original_5")
    public static void buffPower(GameTestHelper h) {
        check(h,"effect_power","minecraft:glass_bottle","minecraft:redstone",
            "minecraft:glowstone_dust","minecraft:ghast_tear","minecraft:spider_eye",
            "minecraft:nether_wart","minecraft:gunpowder","minecraft:emerald");
    }
}
"""
target.write_text(source, encoding="utf-8")
print("PASS v0.81a installed 3 Forge GameTests (all 13 historical ingredient stages)")
