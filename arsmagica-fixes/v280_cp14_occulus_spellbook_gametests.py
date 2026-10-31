#!/usr/bin/env python3
"""CP14 v2.80: 6 REAL Forge GameTests for Oculus pagination and
SpellBook corrupted SelectedSlot/last-container-index safety.

These tests are dedicated-server safe: imports only common Math
and item classes, NO client-only HUD classes. Client GUI-scale/
click/render behavior still needs a true live Minecraft client test.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v280_cp14_occulus_spellbook_gametests.py upstream")
root=Path(sys.argv[1]);pkg="com/github/minecraftschurlimods/arsmagicalegacy"
file=root/"src/main/java"/pkg/"test/EclipseCP14OculusSpellBookGameTests.java"
file.parent.mkdir(parents=True,exist_ok=True)
if file.exists():raise RuntimeError("CP14 Oculus/SpellBook GameTest file duplicate")
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.util.EclipseCP14OculusLayout;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.spellbook.SpellBookItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP14OculusSpellBookGameTests {
    @GameTest(template="empty",batch="eclipse_cp14_book_tabs")
    public static void oculusPageZeroContainsFirstEightTabs(GameTestHelper h){
        for(int index=0;index<8;index++){
            if(EclipseCP14OculusLayout.pageForIndex(index)!=0
                ||EclipseCP14OculusLayout.rowForIndex(index)!=0
                ||EclipseCP14OculusLayout.columnForIndex(index)!=index){
                h.fail("Oculus first 8 tabs have wrong first row geometry");return;
            }
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_book_tabs")
    public static void oculusSecondRowNoLongerOverlapsFirst(GameTestHelper h){
        for(int index=8;index<16;index++){
            if(EclipseCP14OculusLayout.pageForIndex(index)!=0
               ||EclipseCP14OculusLayout.rowForIndex(index)!=1
               ||EclipseCP14OculusLayout.yForIndex(index)
                  ==EclipseCP14OculusLayout.yForIndex(index-8)){
                h.fail("Oculus tabs 8..15 overlap 0..7");return;
            }
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_book_tabs")
    public static void oculusSecondPageTracksStableSparseIds(GameTestHelper h){
        if(EclipseCP14OculusLayout.pageForIndex(15)!=0
          ||EclipseCP14OculusLayout.pageForIndex(16)!=1
          ||EclipseCP14OculusLayout.pageForIndex(47)!=2
          ||EclipseCP14OculusLayout.columnForIndex(31)!=7){
            h.fail("Oculus sparse tab ID or paging broken");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_book_tabs")
    public static void oculusPaginationBoundedAtFirstAndLastPage(GameTestHelper h){
        if(EclipseCP14OculusLayout.clampPage(-4,3)!=0
          ||EclipseCP14OculusLayout.clampPage(400,3)!=3
          ||EclipseCP14OculusLayout.clampPage(1,-1)!=0){
            h.fail("Oculus negative/over-range page not clamped");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_book_tabs")
    public static void spellBookSlotExactlyContainerEndMustReturnEmpty(GameTestHelper h){
        var book=new ItemStack(AMItems.SPELL_BOOK.get());
        if(!SpellBookItem.getSpell(book,SpellBookItem.TOTAL_SPELL_SLOTS).isEmpty()){
            h.fail("SpellBook index 40 must be out of bounds");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14_book_tabs")
    public static void corruptSelectedSpellCannotCastBackupOrNegative(GameTestHelper h){
        var book=new ItemStack(AMItems.SPELL_BOOK.get());
        for(int bad:new int[]{-1,8,39,40,Integer.MAX_VALUE}){
            book.getOrCreateTag().putInt(SpellBookItem.SELECTED_SLOT_KEY,bad);
            if(!SpellBookItem.getSelectedSpell(book).isEmpty()){
                h.fail("Invalid/backup slot "+bad+" would be cast");return;
            }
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
print("CP14 v2.80: six real Forge GameTests DEFINED for Oculus tab pages and SpellBook valid selection, 0 executed")
