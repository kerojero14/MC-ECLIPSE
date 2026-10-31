#!/usr/bin/env python3
"""Nine additional real server-side original 1.10.2 ingredient checks."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v080b_cp3_recipe_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch4GameTests.java"
if f.exists():raise RuntimeError("duplicate CP3 original batch4 tests")
data={
 "slow":"slowness|arsmagicalegacy:green_rune|minecraft:slime_ball",
 "astralDistortion":"astral_distortion|arsmagicalegacy:purple_rune|minecraft:ender_eye",
 "rift":"rift|arsmagicalegacy:white_rune|arsmagicalegacy:purple_rune|minecraft:chest|minecraft:ender_eye",
 "wateryGrave":"watery_grave|arsmagicalegacy:blue_rune|minecraft:stone|minecraft:leather_boots",
 "flight":"flight|arsmagicalegacy:white_rune|minecraft:nether_star|minecraft:ghast_tear",
 "wizardsAutumn":"wizards_autumn|minecraft:oak_sapling|arsmagicalegacy:green_rune|minecraft:stick|minecraft:iron_ingot",
 "divineIntervention":"divine_intervention|arsmagicalegacy:purple_rune|minecraft:red_bed|minecraft:ender_pearl",
 "enderIntervention":"ender_intervention|arsmagicalegacy:purple_rune|minecraft:obsidian|minecraft:obsidian|minecraft:flint_and_steel|minecraft:ender_pearl",
 "grow":"grow|arsmagicalegacy:green_rune|minecraft:bone_meal"}
s="""package com.github.minecraftschurlimods.arsmagicalegacy.test;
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

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3OriginalRecipesBatch4GameTests {
 private static void check(GameTestHelper h,String id,String...items){
     var p=ArsMagicaAPI.get().getSpellPartRegistry().getValue(new ResourceLocation("arsmagicalegacy",id));
     if(p==null){h.fail("missing historical registered spell part "+id);return;}
     var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(p);
     if(data==null||data.recipe()==null||data.recipe().size()!=items.length){
         h.fail("invalid original altar stage count "+id);return;
     }
     for(int i=0;i<items.length;i++){
         var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(items[i]));
         if(item==null || !(data.recipe().get(i) instanceof IngredientSpellIngredient ingredient)
                ||ingredient.getCount()!=1
                ||!ingredient.ingredient().test(new ItemStack(item))
                ||ingredient.ingredient().test(new ItemStack(Items.BEDROCK))){
             h.fail("incorrect original "+id+" ingredient at "+i+" expected "+items[i]);return;
         }
     }
     h.succeed();
 }
"""
for method,string in data.items():
    ids=string.split("|");key,items=ids[0],ids[1:]
    args=",\n     ".join('"'+v+'"' for v in items)
    s+=f'\n @GameTest(template="empty",batch="eclipse_cp3_original_4")\n public static void {method}(GameTestHelper h){{\n     check(h,"{key}",\n     {args});\n }}\n'
s+="}\n";f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s,encoding="utf-8")
print("PASS nine Forge runtime original recipe tests installed, original item order & nonmatching ingredient rejection")
