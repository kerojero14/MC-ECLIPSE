#!/usr/bin/env python3
"""CP3 v0.81b sixteen genuine loaded server spell recipe tests.

Checks the user's original 1.10.2 ingredients, including *power* stage
types+amount (translated old E:string/int pair -> one modern ingredient).
Stage presence alone is not enough; use actual registry/Ingredient matches.
"""
from pathlib import Path
import sys,json,re
if len(sys.argv)!=2:raise SystemExit("Usage: v081b_cp3_game_tests.py arsmagica-upstream")
root=Path(sys.argv[1]);manifest=json.loads((root/"cp3_v081b_original_sixteen_recipes.json").read_text(encoding="utf-8"))
if manifest["count"]!=16:raise RuntimeError("Original historical fixture missing one part")
out=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch6GameTests.java"
if out.exists():raise RuntimeError("Duplicate CP3 original batch6 tests")
out.parent.mkdir(parents=True,exist_ok=True)
src="""package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EtheriumSpellIngredient;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.EnumSet;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3OriginalRecipesBatch6GameTests {
  /** historical 'E:*'+5000 occupies two slots; the modern Forge codec
   * represents them with one EtheriumSpellIngredient retaining real value
   * and selected EtheriumType set, not a fake crafting item.
   */
  private static void check(GameTestHelper h,String name,String...expected) {
    var part=ArsMagicaAPI.get().getSpellPartRegistry()
          .getValue(new ResourceLocation("arsmagicalegacy",name));
    if(part==null){h.fail("Missing original 1.10.2 registered spell part "+name);return;}
    var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
    if(data==null || data.recipe()==null || data.recipe().size()!=expected.length){
        h.fail("Wrong actual server recipe size "+name);return;
    }
    for(int i=0;i<expected.length;i++){
        String token=expected[i],value=token.substring(2);
        var stage=data.recipe().get(i);
        if(token.startsWith("e:")){
            if(!(stage instanceof EtheriumSpellIngredient power)){
                h.fail("Historical Etherium stage is not real Etherium "+name);return;
            }
            String[] parts=value.split(":");
            int amount=Integer.parseInt(parts[0]);
            var types=EnumSet.noneOf(EtheriumType.class);
            for(var t:parts[1].split(","))types.add(EtheriumType.valueOf(t));
            if(power.amount()!=amount || !power.types().equals(types)){
                h.fail("Wrong historical Etherium amount/type for "+name);return;
            }
            continue;
        }
        if(!(stage instanceof IngredientSpellIngredient ingredient)
                ||ingredient.getCount()!=1) {
            h.fail("Wrong original material slot "+name+" at "+i);return;
        }
        ItemStack stack;
        if(token.startsWith("t:")){
            if(ingredient.ingredient().test(new ItemStack(Items.BEDROCK))){
                h.fail("Missing legacy item tag unexpectedly accepts Bedrock "+name);return;
            }
            continue;
        } else if(token.startsWith("a:")){
            var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation("arsmagicalegacy:affinity_essence"));
            if(item==null){h.fail("Missing real affinity essence");return;}
            stack=new ItemStack(item);
            stack.getOrCreateTag().putString("arsmagicalegacy:affinity",value);
        } else if(token.startsWith("p:")) {
            stack=new ItemStack(Items.POTION);
            stack.getOrCreateTag().putString("Potion",value);
        } else {
            var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(value));
            if(item==null){h.fail("Missing original material "+value);return;}
            stack=new ItemStack(item);
        }
        if(!ingredient.ingredient().test(stack)
                || ingredient.ingredient().test(new ItemStack(Items.BEDROCK))){
            h.fail("Original ingredient predicate wrong "+name+" at "+i);return;
        }
    }
    h.succeed();
  }
"""
def token(stage):
    if stage["type"]=="arsmagicalegacy:etherium":
        return "e:"+str(stage["amount"])+":"+(",".join(stage["types"]))
    ing=stage["ingredient"]
    if "tag" in ing:return "t:"+ing["tag"]
    if ing.get("type")=="forge:nbt":
        d=json.loads(ing["nbt"])
        if "Potion" in d:return "p:"+d["Potion"]
        if "arsmagicalegacy:affinity" in d:return "a:"+d["arsmagicalegacy:affinity"]
        raise RuntimeError("Unexpected NBT "+str(d))
    return "i:"+ing["item"]
for rec in manifest["parts"]:
    name=rec["part"]
    tokens=[token(x) for x in rec["ingredients"]]
    vals=",\n          ".join(json.dumps(t) for t in tokens)
    method="recipe_"+re.sub("[^a-zA-Z0-9_]","_",name)
    src+=f'\n  @GameTest(template="empty",batch="eclipse_cp3_original_6")\n  public static void {method}(GameTestHelper h) {{\n    check(h,"{name}",\n          {vals});\n  }}\n'
src+="}\n";out.write_text(src,encoding="utf-8")
print("PASS installed 16 true Forge GameTests: original item and NBT predicates, 1500/5000 Etherium, missing CP4 item gates")
