#!/usr/bin/env python3
"""Paket 1 – CP1 + CP2: define five *real Forge GameTest* methods.
No GameTest is executed until CP15. Tests target the patched menu and
actual Spell.partsWithModifiers(), not mock implementations.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v289_cp1_cp2_regression_gametests.py upstream")
root=Path(sys.argv[1])
test=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP1CP2FinalSafetyGameTests.java"
if test.exists():raise RuntimeError("CP1+CP2 regression tests already installed")
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

import java.util.List;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP1CP2FinalSafetyGameTests {
    private static ISpell starter() {
        return ArsMagicaAPI.get().makeSpell(
            SpellStack.of(List.of(AMSpellParts.DIG.get())),
            ShapeGroup.of(List.of(AMSpellParts.PROJECTILE.get())));
    }

    private static InscriptionTableBlockEntity table(GameTestHelper helper) {
        BlockPos pos=helper.absolutePos(new BlockPos(1,2,1));
        var state=AMBlocks.INSCRIPTION_TABLE.get().defaultBlockState()
            .setValue(InscriptionTableBlock.HALF,InscriptionTableBlock.Half.RIGHT);
        helper.getLevel().setBlock(pos,state,3);
        if(!(helper.getLevel().getBlockEntity(pos) instanceof InscriptionTableBlockEntity be))
            throw new IllegalStateException("Inscription Table BlockEntity missing");
        return be;
    }

    @GameTest(template="empty",batch="eclipse_cp1_cp2_final")
    public static void inscriptionInvalidSlotIndicesCannotCrash(GameTestHelper h) {
        var be=table(h);
        be.setItem(0,new ItemStack(Items.WRITABLE_BOOK));
        var p=h.makeMockPlayer();
        var menu=new InscriptionTableMenu(1,p.getInventory(),be);
        try {
            if(!menu.quickMoveStack(p,-1).isEmpty()
                || !menu.quickMoveStack(p,menu.slots.size()).isEmpty()
                || !be.getItem(0).is(Items.WRITABLE_BOOK))
                h.fail("Invalid quickMove index consumed a book or returned an item");
            else h.succeed();
        } finally {menu.removed(p);}
    }

    @GameTest(template="empty",batch="eclipse_cp1_cp2_final")
    public static void inscriptionFullInventoryRetainsBook(GameTestHelper h) {
        var be=table(h);
        be.onSync(Component.literal("Paket 1"),starter());
        be.setItem(0,new ItemStack(Items.WRITABLE_BOOK));
        var p=h.makeMockPlayer();
        for(int i=0;i<36;i++) p.getInventory().setItem(i,new ItemStack(Items.COBBLESTONE,64));
        var menu=new InscriptionTableMenu(1,p.getInventory(),be);
        try {
            ItemStack result=menu.quickMoveStack(p,0);
            int recipes=0;
            for(int i=0;i<p.getInventory().getContainerSize();i++)
                if(p.getInventory().getItem(i).is(AMItems.SPELL_RECIPE.get()))recipes++;
            if(!result.isEmpty() || !be.getItem(0).is(Items.WRITABLE_BOOK)
                || recipes!=0) h.fail("Full inventory lost or duplicated first-spell book");
            else h.succeed();
        } finally {menu.removed(p);}
    }

    @GameTest(template="empty",batch="eclipse_cp1_cp2_final")
    public static void missingComponentCannotCrashModifierEvaluation(GameTestHelper h) {
        ISpell corrupt=ArsMagicaAPI.get().makeSpell(
            SpellStack.of(List.of()),ShapeGroup.of(List.of(AMSpellParts.PROJECTILE.get())));
        if(!corrupt.partsWithModifiers().isEmpty())
            h.fail("Missing component created phantom modifiers");
        else h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp1_cp2_final")
    public static void emptyShapeGroupCannotCrashModifierEvaluation(GameTestHelper h) {
        ISpell corrupt=ArsMagicaAPI.get().makeSpell(
            SpellStack.of(List.of(AMSpellParts.DIG.get())),ShapeGroup.of(List.of()));
        if(!corrupt.partsWithModifiers().isEmpty())
            h.fail("Empty shape group unexpectedly emitted a castable component");
        else h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp1_cp2_final")
    public static void legitimateShapeAndComponentStillHaveModifiers(GameTestHelper h) {
        ISpell spell=starter();
        if(!spell.isValid() || spell.partsWithModifiers().isEmpty())
            h.fail("Safety guard incorrectly blocked valid projectile dig");
        else h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.288")!=1:
 raise RuntimeError("CP1+CP2 v2.89 requires v2.88")
props.write_text(s.replace("mod_version=1.5.0-restored.288",
                           "mod_version=1.5.0-restored.289",1),encoding="utf-8")
print("CP1+CP2: five Forge GameTests DEFINED, zero run; dedicated server validation pending")
