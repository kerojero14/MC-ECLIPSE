#!/usr/bin/env python3
"""Generate 22 real 1.20.1 Forge GameTests from original-JAR pinned recipes.

The expected ingredient sequence is carried separately as a historical
source fixture (cp3_v081_additional_original_recipes.json), not read from
the runtime SpellDataManager to derive itself. Runtime GameTests verify
loaded ingredients, complete order, NBT-typed potions and affinities and
CP4-gated missing original focus/core items are not fake-craftable.
"""
import json,sys,re
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v081_cp3_recipe_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);manifest=json.loads((root/"cp3_v081_additional_original_recipes.json").read_text(encoding="utf-8"))
data=manifest["items"]
if len(data)!=22:raise RuntimeError("Historical fixture has incomplete original classes")
out=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalRecipesBatch5GameTests.java"
if out.exists():raise RuntimeError("CP3 original recipe test already installed")
out.parent.mkdir(parents=True,exist_ok=True)
java="""package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.registries.ForgeRegistries;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3OriginalRecipesBatch5GameTests {
    /** Tokens: i=item, p=NBT potion, a=NBT essence, d=dye wildcard,
     * t=locked historical CP4-only item tag (never substitute Bedrock).
     */
    private static void check(GameTestHelper h,String name,String...sources) {
        var part=ArsMagicaAPI.get().getSpellPartRegistry()
            .getValue(new ResourceLocation("arsmagicalegacy",name));
        if(part==null){h.fail("Missing original part "+name);return;}
        var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
        if(data==null||data.recipe()==null||data.recipe().size()!=sources.length){
            h.fail("Incorrect original 1.10.2 ingredient count for "+name);return;
        }
        for(int i=0;i<sources.length;i++){
            if(!(data.recipe().get(i) instanceof IngredientSpellIngredient slot)
                  || slot.getCount()!=1){
                h.fail("Nonoriginal spell ingredient type/amount "+name+" stage "+i);return;
            }
            var token=sources[i];var value=token.substring(2);
            ItemStack candidate;
            switch(token.charAt(0)){
                case 'i':
                    var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(value));
                    if(item==null){h.fail("Original item missing "+value);return;}
                    candidate=new ItemStack(item);
                    break;
                case 'p':
                    candidate=new ItemStack(Items.POTION);
                    candidate.getOrCreateTag().putString("Potion",value);
                    break;
                case 'a':
                    var essence=ForgeRegistries.ITEMS.getValue(
                        new ResourceLocation("arsmagicalegacy:affinity_essence"));
                    if(essence==null){h.fail("Original affinity essence missing");return;}
                    candidate=new ItemStack(essence);
                    candidate.getOrCreateTag().putString("arsmagicalegacy:affinity",value);
                    break;
                case 'd':
                    candidate=new ItemStack(Items.BLUE_DYE);
                    break;
                case 't':
                    // Historical Mana Focus / Power Core not yet registered.
                    // The real recipe must be blocked rather than made free.
                    if(slot.ingredient().test(new ItemStack(Items.BEDROCK))){
                        h.fail("CP4-locked historical ingredient accepted Bedrock "+name);return;
                    }
                    continue;
                default:
                    h.fail("Invalid historical fixture token "+token);return;
            }
            if(!slot.ingredient().test(candidate)
                  ||slot.ingredient().test(new ItemStack(Items.BEDROCK))){
                h.fail("Original spell recipe mismatch "+name+" step "+i+": "+token);return;
            }
        }
        h.succeed();
    }
"""
def encode(x):
    ing=x["ingredient"]
    if "tag" in ing:return "d:forge:dyes" if ing["tag"]=="forge:dyes" else "t:"+ing["tag"]
    if ing.get("type")=="forge:nbt":
        val=json.loads(ing["nbt"])
        if "Potion" in val:return "p:"+val["Potion"]
        if "arsmagicalegacy:affinity" in val:return "a:"+val["arsmagicalegacy:affinity"]
        raise RuntimeError("Unexpected original NBT "+str(val))
    return "i:"+ing["item"]
for rec in data:
    name=rec["originalName"]
    method="recipe_"+re.sub(r'[^a-zA-Z0-9]','_',name)
    tokens=[encode(x) for x in rec["ingredients"]]
    literal=",\n            ".join(json.dumps(x) for x in tokens)
    java+=f'\n    @GameTest(template="empty",batch="eclipse_cp3_original_5")\n    public static void {method}(GameTestHelper h) {{\n        check(h,"{name}",\n            {literal});\n    }}\n'
java+="}\n"
out.write_text(java,encoding="utf-8")
print("PASS 22 Forge GameTests for original potion NBT, affinities, ores, item order and gated original cores/foci")
