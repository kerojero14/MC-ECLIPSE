#!/usr/bin/env python3
"""v0.83: runtime Forge checks for seven original focus-gated spell recipes."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v083_cp3_focus_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3OriginalFocusRecipesGameTests.java"
if file.exists():raise RuntimeError("Original Focus GameTests already exist")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EtheriumSpellIngredient;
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
public final class EclipseCP3OriginalFocusRecipesGameTests {
 private static void check(GameTestHelper h,String id,String...items){
    var part=ArsMagicaAPI.get().getSpellPartRegistry()
         .getValue(new ResourceLocation("arsmagicalegacy",id));
    if(part==null){h.fail("Missing spell registry "+id);return;}
    var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
    if(data==null||data.recipe()==null||data.recipe().size()!=items.length){
        h.fail("Original Focus recipe length invalid "+id);return;
    }
    for(int i=0;i<items.length;i++){
        var stage=data.recipe().get(i);
        String expected=items[i];
        if(expected.startsWith("power:")){
            int amount=Integer.parseInt(expected.substring(6));
            if(!(stage instanceof EtheriumSpellIngredient e)||e.amount()!=amount ||
                 !e.types().equals(EnumSet.of(EtheriumType.NEUTRAL))){
                h.fail("Wrong original Focus Etherium "+id+" "+i);return;
            }
            continue;
        }
        if(!(stage instanceof IngredientSpellIngredient is)||is.getCount()!=1){
            h.fail("Expected original item stage "+id+" "+i);return;
        }
        ItemStack stack;
        if(expected.startsWith("affinity:")){
            var essence=ForgeRegistries.ITEMS.getValue(
                new ResourceLocation("arsmagicalegacy","affinity_essence"));
            if(essence==null){h.fail("Missing Arcane Essence");return;}
            stack=new ItemStack(essence);
            stack.getOrCreateTag().putString("arsmagicalegacy:affinity",
                "arsmagicalegacy:"+expected.substring(9));
        } else if(expected.equals("armor:battlemage")||expected.equals("armor:mage")){
            stack=new ItemStack(ForgeRegistries.ITEMS.getValue(
                new ResourceLocation("arsmagicalegacy",
                     expected.substring(6)+"_helmet")));
        } else {
            var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(expected));
            if(item==null){h.fail("Missing Focus / ingredient "+expected);return;}
            stack=new ItemStack(item);
        }
        if(stack.isEmpty() || !is.ingredient().test(stack)
            ||is.ingredient().test(new ItemStack(Items.BEDROCK))){
            h.fail("Original Focus ingredient mismatch "+id+" stage "+i+" "+expected);return;
        }
    }
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp3_focus_recipes")
 public static void fallingStar(GameTestHelper h){
    check(h,"falling_star","affinity:arcane","arsmagicalegacy:arcane_ash",
        "affinity:arcane","arsmagicalegacy:mana_battery","minecraft:lava_bucket");
 }
 @GameTest(template="empty",batch="eclipse_cp3_focus_recipes")
 public static void manaBlast(GameTestHelper h){
    check(h,"mana_blast","arsmagicalegacy:mana_focus","arsmagicalegacy:purple_rune",
        "arsmagicalegacy:greater_focus");
 }
 @GameTest(template="empty",batch="eclipse_cp3_focus_recipes")
 public static void manaLink(GameTestHelper h){
    check(h,"mana_link","arsmagicalegacy:mana_battery","arsmagicalegacy:essence_conduit",
        "arsmagicalegacy:crystal_wrench","arsmagicalegacy:mana_focus");
 }
 @GameTest(template="empty",batch="eclipse_cp3_focus_recipes")
 public static void manaShield(GameTestHelper h){
    check(h,"mana_shield","arsmagicalegacy:mana_focus","armor:battlemage","armor:mage");
 }
 @GameTest(template="empty",batch="eclipse_cp3_focus_recipes")
 public static void beam(GameTestHelper h){
    check(h,"beam","arsmagicalegacy:standard_focus","arsmagicalegacy:topaz",
      "arsmagicalegacy:topaz","arsmagicalegacy:chimerite","arsmagicalegacy:aum",
      "power:500");
 }
 @GameTest(template="empty",batch="eclipse_cp3_focus_recipes")
 public static void self(GameTestHelper h){
    check(h,"self","arsmagicalegacy:aum","arsmagicalegacy:vinteum_dust",
       "arsmagicalegacy:lesser_focus","power:500");
 }
 @GameTest(template="empty",batch="eclipse_cp3_focus_recipes")
 public static void toggle(GameTestHelper h){
    check(h,"toggle","minecraft:lever","arsmagicalegacy:chimerite",
          "arsmagicalegacy:greater_focus");
 }
}
""",encoding="utf-8")
print("PASS v0.83 installed seven real Focus recipe GameTests")
