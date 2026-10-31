#!/usr/bin/env python3
"""Generate 22 Forge GameTests for actual server-loaded CP3 v0.81b recipes."""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v081b_cp3_recipe_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
audit=json.loads((root/"cp3_v081b_original_recipe_evidence.json").read_text(encoding="utf-8"))
path=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch6GameTests.java"
if path.exists():raise RuntimeError("Duplicate CP3 v0.81b Forge GameTests")
path.parent.mkdir(parents=True,exist_ok=True)
src="""package com.github.minecraftschurlimods.arsmagicalegacy.test;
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
/** Reads the actual runtime spell data. Order, typed essence, and negative
    item matches are checked, not just the existence of generated JSON. */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3OriginalRecipesBatch6GameTests {
 private static void verify(GameTestHelper h,String id,String...expected) {
    var part=ArsMagicaAPI.get().getSpellPartRegistry()
        .getValue(new ResourceLocation("arsmagicalegacy",id));
    if(part==null){h.fail("Missing spell registry "+id);return;}
    var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
    if(data==null || data.recipe()==null || data.recipe().size()!=expected.length){
        h.fail("Wrong number of original ingredients "+id);return;
    }
    for(int n=0;n<expected.length;n++){
        if(!(data.recipe().get(n) instanceof IngredientSpellIngredient stage)
            ||stage.getCount()!=1){h.fail(id+" wrong ingredient type at "+n);return;}
        String ingredient=expected[n];
        if(ingredient.startsWith("affinity:")){
            var essence=ForgeRegistries.ITEMS.getValue(new ResourceLocation(
                "arsmagicalegacy","affinity_essence"));
            if(essence==null){h.fail("Missing affinity essence item");return;}
            var correct=new ItemStack(essence);
            correct.getOrCreateTag().putString("arsmagicalegacy:affinity",
                "arsmagicalegacy:"+ingredient.substring(9));
            var incorrect=new ItemStack(essence);
            incorrect.getOrCreateTag().putString("arsmagicalegacy:affinity",
                ingredient.equals("affinity:ice")?"arsmagicalegacy:fire":"arsmagicalegacy:ice");
            if(!stage.ingredient().test(correct) || stage.ingredient().test(incorrect)){
                h.fail(id+" affinity NBT mismatch at "+n);return;
            }
        } else {
            var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(ingredient));
            if(item==null ||!stage.ingredient().test(new ItemStack(item))
                ||stage.ingredient().test(new ItemStack(Items.BEDROCK))){
                h.fail(id+" wrong item "+ingredient+" at "+n);return;
            }
            if(n+1<expected.length && !ingredient.equals(expected[n+1])
                && !expected[n+1].startsWith("affinity:")){
                var other=ForgeRegistries.ITEMS.getValue(new ResourceLocation(expected[n+1]));
                if(other!=null && stage.ingredient().test(new ItemStack(other))){
                    h.fail(id+" erroneously accepts next-stage item at "+n);return;
                }
            }
        }
    }
    h.succeed();
 }
"""
for record in audit["entries"]:
    id=record["modernId"]
    name="recipe"+''.join(part.title() for part in id.split("_"))
    args=",\n         ".join(json.dumps(v) for v in record["historicalOrder"])
    src+=f'\n @GameTest(template="empty",batch="eclipse_cp3_original_6")\n public static void {name}(GameTestHelper h){{\n    verify(h,"{id}",\n         {args});\n }}\n'
src+="}\n"
path.write_text(src,encoding="utf-8")
print("PASS CP3 v0.81b installed",len(audit["entries"]),"Forge recipe tests")
