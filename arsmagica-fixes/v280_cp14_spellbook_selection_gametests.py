#!/usr/bin/env python3
"""CP14 v2.80: six dedicated-server-safe Forge GameTests for the
SpellBook selection and client HUD prerequisite item state.
Oculus paging uses client-only widgets and is covered by the
separate SOURCE/GUI gate, NOT by fake server pixel tests.
These tests are DECLARED but not actually executed in this session.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v280_cp14_spellbook_selection_gametests.py upstream")
root=Path(sys.argv[1])
test=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP14SpellBookGameTests.java"
test.parent.mkdir(parents=True,exist_ok=True)
if test.exists():raise RuntimeError("CP14 v280 SpellBook GameTests duplicate")
test.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.item.spellbook.SpellBookItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP14SpellBookGameTests {
    private static ItemStack bookWithSelection(int slot) {
        ItemStack book=new ItemStack(AMItems.SPELL_BOOK.get());
        book.getOrCreateTag().putInt(SpellBookItem.SELECTED_SLOT_KEY,slot);
        return book;
    }
    @GameTest(template="empty",batch="eclipse_cp14_spellbook")
    public static void negativeLegacySelectedSlotWrapsIntoActiveEight(GameTestHelper h){
        if(SpellBookItem.getSelectedSlot(bookWithSelection(-1))!=7){
            h.fail("SpellBook -1 NBT must resolve to active slot seven");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_spellbook")
    public static void giantCorruptSlotNeverSelectsBackupStorage(GameTestHelper h){
        ItemStack book=bookWithSelection(123456789);
        int active=SpellBookItem.getSelectedSlot(book);
        if(active<0||active>=SpellBookItem.ACTIVE_SPELL_SLOTS){
            h.fail("Corrupt selected slot leaked into backup spell storage");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_spellbook")
    public static void integerMinValueCannotCrashActiveSlotMod(GameTestHelper h){
        if(SpellBookItem.cp14NormalizeActiveSlot(Integer.MIN_VALUE)!=0){
            h.fail("floorMod(Integer.MIN_VALUE,8) must be zero");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_spellbook")
    public static void previousSpellCyclesFromZeroToSeven(GameTestHelper h){
        ItemStack book=bookWithSelection(0);
        SpellBookItem.prevSelectedSlot(book);
        if(SpellBookItem.getSelectedSlot(book)!=7){
            h.fail("Previous selection from slot zero did not wrap to seven");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_spellbook")
    public static void nextSpellCyclesFromSevenToZero(GameTestHelper h){
        ItemStack book=bookWithSelection(7);
        SpellBookItem.nextSelectedSlot(book);
        if(SpellBookItem.getSelectedSlot(book)!=0){
            h.fail("Next selection from slot seven did not wrap to zero");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_spellbook")
    public static void spellBookTotalBoundaryCannotAddressExtraSlot(GameTestHelper h){
        ItemStack book=bookWithSelection(7);
        if(!SpellBookItem.getSpell(book,-1).isEmpty()
           ||!SpellBookItem.getSpell(book,SpellBookItem.TOTAL_SPELL_SLOTS).isEmpty()){
            h.fail("SpellBook invalid inventory index must return empty");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.279")!=1:
 raise RuntimeError("CP14 v2.80 must follow v2.79")
props.write_text(s.replace("mod_version=1.5.0-restored.279",
                           "mod_version=1.5.0-restored.280"),encoding="utf-8")
print("CP14 v2.80: 6 dedicated-server SpellBook GameTests defined, CP14 total 20, none executed")
