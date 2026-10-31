#!/usr/bin/env python3
"""CP3 in-world Forge tests for nine exact historical modifier recipes."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v080c_cp3_modifier_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);target=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalModifiersGameTests.java"
if target.exists():raise RuntimeError("duplicate original modifiers GameTest class")
recipes={
    "bounce":("earth","minecraft:slime_ball"),
    "duration":("air","minecraft:redstone"),
    "gravity":("earth","minecraft:compass"),
    "radius":("fire","minecraft:glowstone_dust","minecraft:tnt"),
    "miningPower":("earth","minecraft:diamond_pickaxe"),
    "range":("arcane","minecraft:arrow","minecraft:snowball","minecraft:redstone"),
    "piercing":("ice","minecraft:arrow","minecraft:emerald"),
    "velocity":("ice","minecraft:feather","minecraft:oak_boat","minecraft:minecart"),
    "runeProcs":("arcane","arsmagicalegacy:blue_rune","arsmagicalegacy:white_rune","arsmagicalegacy:purple_rune","arsmagicalegacy:black_rune")
}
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

/** Reads actual Forge spell-part datapacks; validates NBT typed affinity
 * essence and every following ORIGINAL item in its exact step order.
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3OriginalModifiersGameTests {
 private static void check(GameTestHelper h,String key,String affinity,String...ingredients){
   var spellpart=ArsMagicaAPI.get().getSpellPartRegistry()
       .getValue(new ResourceLocation("arsmagicalegacy",key));
   if(spellpart==null){h.fail("Original modifier missing: "+key);return;}
   var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(spellpart);
   if(data==null || data.recipe()==null || data.recipe().size()!=ingredients.length+1){
       h.fail("Modifier source recipe length wrong: "+key);return;
   }
   var item=ForgeRegistries.ITEMS.getValue(
       new ResourceLocation("arsmagicalegacy","affinity_essence"));
   if(item==null ||!(data.recipe().get(0) instanceof IngredientSpellIngredient essence)){
       h.fail("Affinity essence missing for "+key);return;
   }
   var typed=new ItemStack(item);
   typed.getOrCreateTag().putString("arsmagicalegacy:affinity","arsmagicalegacy:"+affinity);
   if(!essence.ingredient().test(typed)){
       h.fail("Wrong original "+affinity+" affinity essence for "+key);return;
   }
   for(int i=0;i<ingredients.length;i++){
       var expected=ForgeRegistries.ITEMS.getValue(new ResourceLocation(ingredients[i]));
       if(expected==null
          || !(data.recipe().get(i+1) instanceof IngredientSpellIngredient stage)
          || stage.getCount()!=1
          || !stage.ingredient().test(new ItemStack(expected))
          || stage.ingredient().test(new ItemStack(Items.BEDROCK))){
             h.fail("Wrong original modifier item "+key+" step="+i);return;
       }
   }
   h.succeed();
 }
"""
for method,(aff,*items) in recipes.items():
    key={'miningPower':'mining_power','runeProcs':'rune_procs'}.get(method,method)
    vals=",\n    ".join('"'+v+'"' for v in items)
    s+=f'\n @GameTest(template="empty",batch="eclipse_cp3_original_modifiers")\n public static void {method}(GameTestHelper h){{\n   check(h,"{key}","{aff}",\n    {vals});\n }}\n'
s+="}\n";target.parent.mkdir(parents=True,exist_ok=True);target.write_text(s,encoding="utf-8")
print("PASS nine historical Forge modifier GameTests, including typed affinity NBT and each vanilla ingredient")
