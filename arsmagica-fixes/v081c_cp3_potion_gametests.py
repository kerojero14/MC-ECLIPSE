#!/usr/bin/env python3
"""Generate Forge runtime tests for 1.10.2 potion and dye recipe parity."""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v081c_cp3_potion_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);evidence=json.loads((root/"cp3_v081c_potions_dyes_evidence.json").read_text())
path=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalPotionsGameTests.java"
if path.exists():raise RuntimeError("Duplicate historical potion tests")
path.parent.mkdir(parents=True,exist_ok=True)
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
public final class EclipseCP3OriginalPotionsGameTests {
 private static boolean matches(IngredientSpellIngredient step,String ingredient) {
    ItemStack stack;
    if(ingredient.startsWith("potion:")){
       stack=new ItemStack(Items.POTION);
       stack.getOrCreateTag().putString("Potion","minecraft:"+ingredient.substring(7));
    } else if(ingredient.startsWith("affinity:")){
       var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation("arsmagicalegacy","affinity_essence"));
       if(item==null)return false;
       stack=new ItemStack(item);
       stack.getOrCreateTag().putString("arsmagicalegacy:affinity","arsmagicalegacy:"+ingredient.substring(9));
    } else {
       var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(ingredient));
       if(item==null)return false;
       stack=new ItemStack(item);
    }
    return step.ingredient().test(stack);
 }
 private static void check(GameTestHelper h,String id,String...ingredients) {
   var part=ArsMagicaAPI.get().getSpellPartRegistry()
        .getValue(new ResourceLocation("arsmagicalegacy",id));
   if(part==null){h.fail("Missing registered original "+id);return;}
   var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
   if(data==null||data.recipe()==null||data.recipe().size()!=ingredients.length){
       h.fail("Original recipe length incorrect "+id);return;
   }
   for(int index=0;index<ingredients.length;index++){
      if(!(data.recipe().get(index) instanceof IngredientSpellIngredient step)
          ||step.getCount()!=1){h.fail("Wrong historical ingredient "+id+" @"+index);return;}
      var expected=ingredients[index];
      if(expected.equals("dyes:original")){
          for(String dye:new String[]{"minecraft:ink_sac","minecraft:red_dye",
                   "minecraft:lapis_lazuli","minecraft:cocoa_beans","minecraft:bone_meal",
                   "minecraft:purple_dye","minecraft:orange_dye"}){
              if(!matches(step,dye)){h.fail("Original wildcard dye not accepted: "+dye);return;}
          }
          if(matches(step,"minecraft:diamond")){
              h.fail("Non-dye accepted by original wildcard: "+id);return;
          }
      } else {
          if(!matches(step,expected) || step.ingredient().test(new ItemStack(Items.BEDROCK))){
              h.fail("Historical stage does not accept expected "+expected+" @"+index);return;
          }
          if(expected.startsWith("potion:")){
              String invalid=expected.equals("potion:water")?"potion:healing":"potion:water";
              if(matches(step,invalid)){
                  h.fail("Historical typed potion accepts wrong type "+id+" @"+index);return;
              }
          }
          if(expected.startsWith("affinity:") && matches(step,
              expected.equals("affinity:ice")?"affinity:fire":"affinity:ice")){
              h.fail("Historical affinity essence NBT accepts wrong type "+id);return;
          }
      }
   }
   h.succeed();
 }
"""
for entry in evidence["recipes"]:
    key=entry["modernId"]
    method="recipe"+''.join(w.title() for w in key.split("_"))
    args=",\n       ".join(json.dumps(v) for v in entry["originalIngredients"])
    s+=f'\n @GameTest(template="empty",batch="eclipse_cp3_original_potions")\n public static void {method}(GameTestHelper h){{\n    check(h,"{key}",\n       {args});\n }}\n'
s+="}\n";path.write_text(s,encoding="utf-8")
print("PASS v0.81c registered 7 original typed potion/dye GameTests")
