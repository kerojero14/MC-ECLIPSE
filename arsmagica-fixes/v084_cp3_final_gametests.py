#!/usr/bin/env python3
"""Forge in-world tests for the final eight historical CP3 recipe arrays.

These are recipe-datapack tests, NOT an assertion of survival and multiplayer
complete gameplay. The Nauseate original End Portal is intentionally gated.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v084_cp3_final_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3FinalHistoricalRecipeGameTests.java"
if file.exists():raise RuntimeError("CP3 v0.84 test class already installed")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EtheriumSpellIngredient;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.PhylacterySpellIngredient;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.Set;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3FinalHistoricalRecipeGameTests {
    private static void verify(GameTestHelper helper,String key,String...recipe){
        var part=ArsMagicaAPI.get().getSpellPartRegistry()
            .getValue(new ResourceLocation("arsmagicalegacy",key));
        if(part==null){helper.fail("Unregistered historical part "+key);return;}
        var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
        if(data==null || data.recipe()==null ||data.recipe().size()!=recipe.length){
            helper.fail("Wrong 1.10.2 recipe stage count "+key);return;
        }
        for(int i=0;i<recipe.length;i++){
            String id=recipe[i];
            var stage=data.recipe().get(i);
            if(id.equals("phylactery:empty")||id.equals("phylactery:full")){
                if(!(stage instanceof PhylacterySpellIngredient)){
                    helper.fail("Expected original empty/full phylactery at "+key+" "+i);
                    return;
                }
                continue;
            }
            if(id.equals("power:dark:1500")){
                if(!(stage instanceof EtheriumSpellIngredient e)
                   ||e.amount()!=1500||!e.types().equals(Set.of(EtheriumType.DARK))){
                    helper.fail("Original DARK 1500 Etherium cost changed "+key);
                    return;
                }
                continue;
            }
            if(!(stage instanceof IngredientSpellIngredient ingredient)
               ||ingredient.getCount()!=1){
                helper.fail("Original item stage incorrect "+key+" index="+i);
                return;
            }
            if(id.equals("affinity:life")){
                var life=ForgeRegistries.ITEMS.getValue(
                    new ResourceLocation("arsmagicalegacy","affinity_essence"));
                if(life==null){helper.fail("Missing LIFE essence");return;}
                var correct=new ItemStack(life);
                correct.getOrCreateTag().putString("arsmagicalegacy:affinity",
                    "arsmagicalegacy:life");
                var wrong=new ItemStack(life);
                wrong.getOrCreateTag().putString("arsmagicalegacy:affinity",
                    "arsmagicalegacy:fire");
                if(!ingredient.ingredient().test(correct)
                   ||ingredient.ingredient().test(wrong)){
                    helper.fail("Original LIFE-only reagent accepts wrong affinity "+key);
                    return;
                }
            } else if(id.equals("tag:binding")){
                var catalyst=ForgeRegistries.ITEMS.getValue(
                    new ResourceLocation("arsmagicalegacy","binding_catalyst_sword"));
                if(catalyst==null ||!ingredient.ingredient().test(new ItemStack(catalyst))
                   ||ingredient.ingredient().test(new ItemStack(Items.BEDROCK))){
                    helper.fail("Binding wildcard catalyst tag broken");return;
                }
            }else{
                var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(id));
                if(item==null ||!ingredient.ingredient().test(new ItemStack(item))
                   ||ingredient.ingredient().test(new ItemStack(Items.BEDROCK))){
                    helper.fail("Historical item mismatch "+key+" @"+i+" "+id);
                    return;
                }
                if(i+1<recipe.length && recipe[i+1].contains(":")
                    && !id.equals(recipe[i+1])
                    && !recipe[i+1].startsWith("phylactery:")
                    && !recipe[i+1].startsWith("power:")
                    && !recipe[i+1].startsWith("affinity:")
                    && !recipe[i+1].startsWith("tag:")){
                    var other=ForgeRegistries.ITEMS.getValue(
                        new ResourceLocation(recipe[i+1]));
                    if(other!=null && ingredient.ingredient().test(new ItemStack(other))){
                        helper.fail("Unexpected next-stage ingredient accepted "+key+" @"+i);
                        return;
                    }
                }
            }
        }
        helper.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp3_final_original")
    public static void charm(GameTestHelper h){
        verify(h,"charm","arsmagicalegacy:red_rune","affinity:life","phylactery:empty");
    }
    @GameTest(template="empty",batch="eclipse_cp3_final_original")
    public static void daylight(GameTestHelper h){
        verify(h,"daylight","arsmagicalegacy:sunstone","minecraft:clock",
               "arsmagicalegacy:pure_essence_core");
    }
    @GameTest(template="empty",batch="eclipse_cp3_final_original")
    public static void moonrise(GameTestHelper h){
        verify(h,"moonrise","arsmagicalegacy:moonstone","minecraft:clock",
               "arsmagicalegacy:pure_essence_core");
    }
    @GameTest(template="empty",batch="eclipse_cp3_final_original")
    public static void nausea(GameTestHelper h){
        verify(h,"nausea","arsmagicalegacy:original_end_portal_block_reagent");
    }
    @GameTest(template="empty",batch="eclipse_cp3_final_original")
    public static void summon(GameTestHelper h){
        verify(h,"summon","arsmagicalegacy:chimerite",
             "arsmagicalegacy:purified_vinteum_dust","arsmagicalegacy:cerublossom",
             "arsmagicalegacy:monster_focus","phylactery:full","power:dark:1500");
    }
    @GameTest(template="empty",batch="eclipse_cp3_final_original")
    public static void dismembering(GameTestHelper h){
        verify(h,"dismembering","arsmagicalegacy:base_essence_core",
            "minecraft:wither_skeleton_skull","minecraft:bone");
    }
    @GameTest(template="empty",batch="eclipse_cp3_final_original")
    public static void prosperity(GameTestHelper h){
        verify(h,"prosperity","minecraft:gold_ingot",
            "arsmagicalegacy:base_essence_core","minecraft:gold_ingot");
    }
    @GameTest(template="empty",batch="eclipse_cp3_final_original")
    public static void binding(GameTestHelper h){
        verify(h,"binding","arsmagicalegacy:chimerite","minecraft:wooden_sword",
           "minecraft:stone_shovel","minecraft:iron_hoe","minecraft:golden_axe",
           "minecraft:diamond_pickaxe","tag:binding");
    }
}
""",encoding="utf-8")
print("PASS CP3 v0.84 generated eight Forge recipe stage GameTests")
