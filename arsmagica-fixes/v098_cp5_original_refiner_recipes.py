#!/usr/bin/env python3
"""CP5 v0.98: bytecode-mapped ALL 25 historical Essence Refiner recipes.

Original JAR SHA256:
0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006
Source: javap -c -p am2.api.recipes.RecipesEssenceRefiner
Machine recipe order: 5 input slots 0..4, output slot 5, keystone 6..8.
Outputs 1..19 Affinity Essences, recipe 20 Base Core meta0,
21 High Core meta1, 22/23 Pure Core meta2, 24/25 Deficit Crystal.
Original core materials were *NOT* ordinary crafting-table recipes.
Some historical 1.10.2 block-state/meta inputs (LEAVES/SNOW/POTION)
require version-aware matching; don't invent survival replacements.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v098_cp5_original_refiner_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def change(rel,old,new):
    file=src/rel;text=file.read_text(encoding="utf-8")
    if text.count(old)!=1:raise RuntimeError("CP5 refiner registries moved "+rel+" matches "+str(text.count(old)))
    file.write_text(text.replace(old,new,1),encoding="utf-8")
change("common/init/AMItems.java",
    '    RegistryObject<Item>                         PURIFIED_VINTEUM_DUST            = registerItem64("purified_vinteum_dust");',
    '    RegistryObject<Item>                         PURIFIED_VINTEUM_DUST            = registerItem64("purified_vinteum_dust");\n'
    '    RegistryObject<Item> HIGH_ESSENCE_CORE = registerItem64("high_essence_core");\n'
    '    RegistryObject<Item> DEFICIT_CRYSTAL = registerItem64("deficit_crystal");')
# The 25 arrays below are copied in exact historical ordering from
# RecipesEssenceRefiner.InitRecipes(), not selected "example" recipes.
a="arsmagicalegacy:";m="minecraft:"
ASH=a+"arcane_ash"
def row(*parts):return list(parts)
original=[
(row(ASH,ASH,ASH,ASH,ASH),"affinity:arcane"),
(row(m+"dirt",m+"stone",ASH,m+"stone",m+"obsidian"),"affinity:earth"),
(row(m+"feather",a+"tarma_root",ASH,a+"tarma_root",m+"feather"),"affinity:air"),
(row(a+"tarma_root",m+"feather",ASH,m+"feather",a+"tarma_root"),"affinity:air"),
(row(m+"coal",m+"blaze_powder",ASH,m+"blaze_powder",m+"coal"),"affinity:fire"),
(row(m+"blaze_powder",m+"coal",ASH,m+"coal",m+"blaze_powder"),"affinity:fire"),
(row(a+"wakebloom",m+"water_bucket",ASH,m+"water_bucket",a+"wakebloom"),"affinity:water"),
(row(m+"water_bucket",a+"wakebloom",ASH,a+"wakebloom",m+"water_bucket"),"affinity:water"),
(row(m+"potion",a+"wakebloom",ASH,a+"wakebloom",m+"potion"),"affinity:water"),
(row(a+"wakebloom",m+"potion",ASH,m+"potion",a+"wakebloom"),"affinity:water"),
(row(m+"snow_block",m+"ice",ASH,m+"ice",m+"snow_block"),"affinity:ice"),
(row(m+"ice",m+"snow_block",ASH,m+"snow_block",m+"ice"),"affinity:ice"),
(row(m+"redstone",m+"glowstone_dust",ASH,m+"glowstone_dust",m+"redstone"),"affinity:lightning"),
(row(m+"glowstone_dust",m+"redstone",ASH,m+"redstone",m+"glowstone_dust"),"affinity:lightning"),
(row(m+"oak_leaves",m+"lily_pad",ASH,m+"cactus",m+"vine"),"affinity:nature"),
(row(m+"egg",m+"golden_apple",ASH,m+"golden_apple",m+"egg"),"affinity:life"),
(row(m+"golden_apple",m+"egg",ASH,m+"egg",m+"golden_apple"),"affinity:life"),
(row(m+"ender_pearl",m+"ender_eye",ASH,m+"ender_eye",m+"ender_pearl"),"affinity:ender"),
(row(m+"ender_eye",m+"ender_pearl",ASH,m+"ender_pearl",m+"ender_eye"),"affinity:ender"),
(row("affinity:air","affinity:water",ASH,"affinity:fire","affinity:earth"),"core:base"),
(row("affinity:lightning","affinity:ice",ASH,"affinity:nature","affinity:arcane"),"core:high"),
(row("core:high","affinity:life",m+"diamond","affinity:ender","core:base"),"core:pure"),
(row("core:high","affinity:ender",m+"diamond","affinity:life","core:base"),"core:pure"),
(row("affinity:ender",m+"magma_cream",m+"emerald",m+"obsidian","affinity:ender"),"crystal:deficit"),
(row("affinity:ender",m+"obsidian",m+"emerald",m+"magma_cream","affinity:ender"),"crystal:deficit"),
]
if len(original)!=25 or any(len(inputs)!=5 for inputs,_ in original):
    raise RuntimeError("Original Essence Refiner bytecode recipe count mismatch")
# Machine recipe manifest = human/machine-auditable evidence; Java has the
# SAME 25 historical constant recipes compiled as real match operations.
manifest=root/"src/main/generated/data/arsmagicalegacy/machine_recipes/essence_refiner.json"
manifest.parent.mkdir(parents=True,exist_ok=True)
if manifest.exists():raise RuntimeError("Existing refiner machine recipe manifest conflict")
manifest.write_text(json.dumps({
    "source":"ArsMagica2-1.10.2-1.5.1-19.jar/am2.api.recipes.RecipesEssenceRefiner",
    "machine":"arsmagicalegacy:essence_refiner",
    "recipeCount":25,"ticks":400,
    "etheriumPerTick":"12.5","allowedEtherium":["NEUTRAL","DARK"],
    "inputs":[{"slots":inputs,"result":output} for inputs,output in original]
},indent=2)+"\n",encoding="utf-8")
recipesJava=src/"common/block/refiner/EclipseEssenceRefinerRecipes.java"
recipesJava.parent.mkdir(parents=True,exist_ok=True)
if recipesJava.exists():raise RuntimeError("Duplicate real refiner recipe class")
recipeLines=",\n".join('        new Recipe(new String[]{'+",".join('"'+v+'"' for v in ingredients)+'},"'+result+'")'
                      for ingredients,result in original)
java=r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.Container;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionUtils;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.List;

/** All 25 original bytecode-extracted, position-sensitive machine recipes.
 * Includes the actual historical Base->High->Pure Core progression.
 */
public final class EclipseEssenceRefinerRecipes {
    public record Recipe(String[] ingredients,String output){}
    public static final List<Recipe> ORIGINAL=List.of(
__ROWS__
    );
    private EclipseEssenceRefinerRecipes(){}

    public static boolean matches(Recipe recipe,Container inventory){
        for(int slot=0;slot<5;slot++){
            ItemStack stack=inventory.getItem(slot);
            if(stack.isEmpty()||!matchesIngredient(recipe.ingredients()[slot],stack))
                return false;
        }
        return true;
    }
    public static Recipe find(Container inventory){
        for(Recipe candidate:ORIGINAL)if(matches(candidate,inventory))return candidate;
        return null;
    }
    private static boolean matchesIngredient(String id,ItemStack stack){
        if(id.startsWith("affinity:")){
            return stack.is(AMItems.AFFINITY_ESSENCE.get())
                && ArsMagicaAPI.get().getAffinityHelper().getAffinityForStack(stack)
                    .getId().equals(new ResourceLocation("arsmagicalegacy",id.substring(9)));
        }
        return switch(id){
            case "core:base" -> stack.is(AMItems.BASE_ESSENCE_CORE.get());
            case "core:high" -> stack.is(AMItems.HIGH_ESSENCE_CORE.get());
            case "core:pure" -> stack.is(AMItems.PURE_ESSENCE_CORE.get());
            // A 1.10.2 potion with default metadata is a WATER potion,
            // not arbitrary power/healing/poison potion NBT.
            case "minecraft:potion" -> stack.is(Items.POTION)
                    && PotionUtils.getPotion(stack)==Potions.WATER;
            default -> {
                var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(id));
                yield item!=null && stack.is(item);
            }
        };
    }
    public static ItemStack output(Recipe recipe){
        String out=recipe.output();
        if(out.startsWith("affinity:")){
            return ArsMagicaAPI.get().getAffinityHelper().getEssenceForAffinity(
                new ResourceLocation("arsmagicalegacy",out.substring(9)));
        }
        return switch(out){
            case "core:base" -> new ItemStack(AMItems.BASE_ESSENCE_CORE.get());
            case "core:high" -> new ItemStack(AMItems.HIGH_ESSENCE_CORE.get());
            case "core:pure" -> new ItemStack(AMItems.PURE_ESSENCE_CORE.get());
            case "crystal:deficit" -> new ItemStack(AMItems.DEFICIT_CRYSTAL.get());
            default -> ItemStack.EMPTY;
        };
    }
}
""".replace("__ROWS__",recipeLines)
recipesJava.write_text(java,encoding="utf-8")
for name,english,german in (
 ("high_essence_core","High Essence Core","Hoher Essenzkern"),
 ("deficit_crystal","Deficit Crystal","Defizitkristall")
):
    asset=root/"src/main/resources/assets/arsmagicalegacy"
    model=asset/"models/item"/(name+".json")
    if model.exists():raise RuntimeError("Original CP5 material model collision "+name)
    model.parent.mkdir(parents=True,exist_ok=True)
    model.write_text(json.dumps({"parent":"minecraft:item/generated",
                    "textures":{"layer0":"arsmagicalegacy:item/"+name}},indent=2)+"\n",encoding="utf-8")
    for locale,title in (("en_us",english),("de_de",german)):
        f=asset/"lang"/(locale+".json")
        d=json.loads(f.read_text(encoding="utf-8"))
        key="item.arsmagicalegacy."+name
        if key in d:raise RuntimeError("CP5 material translation key exists "+key)
        d[key]=title
        f.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print("PASS CP5 v0.98 original 25 position-sensitive Essence Refiner recipes: 19 Affinity Essences, Base/High/Pure Cores and Deficit Crystal")
