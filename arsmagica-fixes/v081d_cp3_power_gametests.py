#!/usr/bin/env python3
"""Forge checks verify actual stored order, Etherium type sets and charges."""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v081d_cp3_power_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
evidence=json.loads((root/"cp3_v081d_power_recipe_evidence.json").read_text())
f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3HistoricalPowerRecipeGameTests.java"
if f.exists():raise RuntimeError("Duplicate CP3 historical energy tests")
f.parent.mkdir(parents=True,exist_ok=True)
src="""package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EtheriumSpellIngredient;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.EnumSet;
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3HistoricalPowerRecipeGameTests {
 private static void check(GameTestHelper h,String name,String...expected) {
    var part=ArsMagicaAPI.get().getSpellPartRegistry()
        .getValue(new ResourceLocation("arsmagicalegacy",name));
    if(part==null){h.fail("Historical shape not registered "+name);return;}
    var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
    if(data==null||data.recipe()==null||data.recipe().size()!=expected.length){
        h.fail("Historical shape stages missing "+name);return;
    }
    for(int i=0;i<expected.length;i++){
        String value=expected[i];
        var ingredient=data.recipe().get(i);
        if(value.startsWith("etherium:")){
            String[] parts=value.split(":");
            EnumSet<EtheriumType> exact=EnumSet.noneOf(EtheriumType.class);
            for(String token:parts[2].split(","))exact.add(EtheriumType.valueOf(token));
            if(!(ingredient instanceof EtheriumSpellIngredient energy)
                 ||energy.amount()!=Integer.parseInt(parts[1])||!energy.types().equals(exact)){
                h.fail("Wrong Etherium amount/type at "+name+" stage "+i);return;
            }
        }else{
            if(!(ingredient instanceof IngredientSpellIngredient itemStage)
              ||itemStage.getCount()!=1){
                h.fail("Wrong physical ingredient at "+name+" stage "+i);return;
            }
            ItemStack correct;
            if(value.startsWith("affinity:")){
                var essence=ForgeRegistries.ITEMS.getValue(
                    new ResourceLocation("arsmagicalegacy","affinity_essence"));
                if(essence==null){h.fail("Missing affinity essence");return;}
                correct=new ItemStack(essence);
                correct.getOrCreateTag().putString("arsmagicalegacy:affinity",
                    "arsmagicalegacy:"+value.substring(9));
            }else if(value.startsWith("potion:")){
                correct=new ItemStack(Items.POTION);
                correct.getOrCreateTag().putString("Potion","minecraft:"+value.substring(7));
                var wrong=new ItemStack(Items.POTION);
                wrong.getOrCreateTag().putString("Potion","minecraft:water");
                if(itemStage.ingredient().test(wrong)){
                    h.fail("Contingency accepted wrong potion "+name);return;
                }
            }else{
                var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(value));
                if(item==null){h.fail("Unregistered ingredient "+value);return;}
                correct=new ItemStack(item);
            }
            if(!itemStage.ingredient().test(correct)||
                 itemStage.ingredient().test(new ItemStack(Items.BEDROCK))){
                h.fail("Wrong original ingredient "+name+" step "+i+" expected "+value);return;
            }
        }
    }
    h.succeed();
 }
"""
for spec in evidence["entries"]:
    key=spec["modernId"];method="recipe"+''.join(x.title() for x in key.split("_"))
    values=",\n        ".join(json.dumps(v) for v in spec["originalIngredientsAndPower"])
    src+=f'\n @GameTest(template="empty",batch="eclipse_cp3_historical_power")\n public static void {method}(GameTestHelper h){{\n  check(h,"{key}",\n        {values});\n }}\n'
src+="}\n"
f.write_text(src,encoding="utf-8")
print("PASS CP3 v0.81d installed",len(evidence["entries"]),"real historical Etherium recipe GameTests")
