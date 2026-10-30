#!/usr/bin/env python3
"""CP12 v2.35: Four Forge GameTest definitions exercising Spell Export's
real ISpellIngredient adapter and subtype-8 Ghost Item filters.
Created but NOT executed; source-only test definitions.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v235_cp12_spell_export_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12SpellExportGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("Spell Export GameTests already exist")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EtheriumSpellIngredient;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP12SpellExportGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    @GameTest(template="empty",batch="eclipse_cp12_spell_export")
    public static void actualIngredientPreviewGivesCorrectItemAndCount(GameTestHelper h){
        var required=new IngredientSpellIngredient(Ingredient.of(Items.DIAMOND),3);
        var preview=EclipseCrystalMarkerBlockEntity.previewNextIngredient(required);
        if(!preview.is(Items.DIAMOND)||preview.getCount()!=3){
            h.fail("Spell Export failed real upcoming ingredient sample");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_spell_export")
    public static void EtheriumStagesCannotGenerateFakePhysicalItems(GameTestHelper h){
        var power=new EtheriumSpellIngredient(EtheriumType.NEUTRAL,10);
        if(!EclipseCrystalMarkerBlockEntity.previewNextIngredient(power).isEmpty()){
            h.fail("Spell Export invented a physical item for Etherium");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_spell_export")
    public static void EmptySpellPlanCannotLeaveStaleFabricatedItem(GameTestHelper h){
        if(!EclipseCrystalMarkerBlockEntity.previewNextIngredient(null).isEmpty()){
            h.fail("Null Spell Export ingredient created item");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_spell_export")
    public static void TypeEightHasLiveGhostInventory(GameTestHelper h){
        h.setBlock(P,AMBlocks.CRYSTAL_MARKER.get().defaultBlockState()
            .setValue(EclipseCrystalMarkerBlock.TYPE,8));
        var marker=(EclipseCrystalMarkerBlockEntity)h.getBlockEntity(P);
        if(marker==null||marker.type()!=8||!EclipseCrystalMarkerBlock.hasFilters(8)){
            h.fail("Spell Export type 8 lacks original filter slots");return;
        }
        marker.setGhostFilter(0,new ItemStack(Items.EMERALD,5));
        if(marker.getFilterCount(new ItemStack(Items.EMERALD))!=5){
            h.fail("Spell Export 5-item sample was not saved in ghost slots");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.234")!=1:
 raise RuntimeError("CP12 v2.35 follows v2.34")
props.write_text(s.replace("mod_version=1.5.0-restored.234","mod_version=1.5.0-restored.235"),
 encoding="utf-8")
print("CP12 v2.35: 4 Spell Export GameTests defined; 36 CP12 defined total, zero executed")
