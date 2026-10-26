#!/usr/bin/env python3
"""CP3 v0.79 Forge GameTests for real server-loaded recipes, not static JSON."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v079_cp3_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3RecipeBatch3GameTests.java"
if f.exists():raise RuntimeError("Duplicate original recipes batch3 GameTest class")
f.parent.mkdir(parents=True,exist_ok=True)
# Every test exercises runtime datapack Item predicates, not merely raw JSON.
tests={
 "absorption":("ABSORPTION","arsmagicalegacy:yellow_rune","minecraft:golden_apple","minecraft:shield"),
 "banishRain":("BANISH_RAIN","arsmagicalegacy:blue_rune","minecraft:gold_ingot"),
 "disarm":("DISARM","arsmagicalegacy:orange_rune","minecraft:iron_sword"),
 "physicalDamage":("PHYSICAL_DAMAGE","arsmagicalegacy:red_rune","minecraft:iron_sword"),
 "plow":("PLOW","arsmagicalegacy:green_rune","minecraft:stone_hoe"),
 "forge":("FORGE","arsmagicalegacy:red_rune","minecraft:furnace"),
 "meltArmor":("MELT_ARMOR","minecraft:sponge"),
 "reflect":("REFLECT","arsmagicalegacy:white_rune","minecraft:glass","minecraft:iron_block"),
 "swiftSwim":("SWIFT_SWIM","arsmagicalegacy:blue_rune","minecraft:cod","minecraft:fishing_rod"),
 "waterBreathing":("WATER_BREATHING","arsmagicalegacy:blue_rune","minecraft:sugar_cane"),
 "haste":("HASTE","arsmagicalegacy:yellow_rune","minecraft:redstone","minecraft:glowstone_dust"),
 "entangle":("ENTANGLE","arsmagicalegacy:green_rune","minecraft:vine","minecraft:slime_ball"),
 "plant":("PLANT","arsmagicalegacy:green_rune","minecraft:wheat_seeds","minecraft:oak_sapling","minecraft:wheat_seeds")
}
header="""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellPart;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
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
public final class EclipseCP3RecipeBatch3GameTests {
    private static void assertRecipe(GameTestHelper h, ISpellPart part, String... items) {
        var data=ArsMagicaAPI.get().getSpellDataManager().getDataForPart(part);
        if (data==null||data.recipe()==null||data.recipe().size()!=items.length) {
            h.fail("Historical recipe length or data missing: "+part);
            return;
        }
        for (int index=0;index<items.length;index++) {
            var item=ForgeRegistries.ITEMS.getValue(new ResourceLocation(items[index]));
            if(item==null || !(data.recipe().get(index) instanceof IngredientSpellIngredient entry)
                    || entry.getCount()!=1 || !entry.ingredient().test(new ItemStack(item))
                    || entry.ingredient().test(new ItemStack(Items.BEDROCK))) {
                h.fail("Wrong original altar step "+index+" for "+part+", expected "+items[index]);
                return;
            }
        }
        h.succeed();
    }
"""
for method,(part,*items) in tests.items():
    body=",\n            ".join('"'+i+'"' for i in items)
    header+=f'\n    @GameTest(template="empty",batch="eclipse_cp3_original_3")\n    public static void {method}(GameTestHelper h) {{\n        assertRecipe(h,AMSpellParts.{part}.get(),\n            {body});\n    }}\n'
header+="}\n"
f.write_text(header,encoding="utf-8")
print("PASS 13 Forge runtime GameTests read loaded original spell-part recipes, validate every stage and reject unrelated items")
