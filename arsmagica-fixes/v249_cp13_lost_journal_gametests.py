#!/usr/bin/env python3
"""CP13 v2.49: four discoverable Forge GameTests for original-style
Lost Journal fragments and NBT; actual legacy story prose is absent
from the user's JAR and is NOT claimed as restored.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v249_cp13_lost_journal_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13LostJournalGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 Lost Journal GameTests already exist")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseLostJournalItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP13LostJournalGameTests {
    @GameTest(template="empty",batch="eclipse_cp13_lost_journal")
    public static void fourOriginalStyleVolumesRetainUniquePartNBT(GameTestHelper h){
        for(int part=0;part<4;part++){
            ItemStack book=EclipseLostJournalItem.fragment(
                AMItems.LOST_JOURNAL.get(),part);
            if(book.isEmpty()||!book.is(AMItems.LOST_JOURNAL.get())
                ||book.getCount()!=1||EclipseLostJournalItem.volume(book)!=part
                ||!book.getOrCreateTag().contains("title")){
                h.fail("Lost Journal fragment "+part+" NBT missing");return;
            }
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_lost_journal")
    public static void storyPartIsSafeClampedToFourVolumes(GameTestHelper h){
        ItemStack book=EclipseLostJournalItem.fragment(AMItems.LOST_JOURNAL.get(),999);
        if(EclipseLostJournalItem.volume(book)!=3){
            h.fail("Untrusted story_part not safely clamped");return;
        }
        book.getOrCreateTag().putInt("story_part",-1000);
        if(EclipseLostJournalItem.volume(book)!=0){
            h.fail("Negative story part not clamped");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_lost_journal")
    public static void journalPartSurvivesInventorySaveReload(GameTestHelper h){
        ItemStack original=EclipseLostJournalItem.fragment(AMItems.LOST_JOURNAL.get(),2);
        ItemStack restored=ItemStack.of(original.save(new CompoundTag()));
        if(!restored.is(AMItems.LOST_JOURNAL.get())
           ||EclipseLostJournalItem.volume(restored)!=2){
            h.fail("Saved world lost Lost Journal volume ID");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_lost_journal")
    public static void lootFragmentCanNotBeStackedForDuplication(GameTestHelper h){
        ItemStack item=EclipseLostJournalItem.fragment(AMItems.LOST_JOURNAL.get(),1);
        if(item.getMaxStackSize()!=1){
            h.fail("Original Lost Journal must be an unstackable collectible");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.248")!=1:
 raise RuntimeError("v2.49 must follow v2.48")
props.write_text(v.replace("mod_version=1.5.0-restored.248",
                           "mod_version=1.5.0-restored.249"),encoding="utf-8")
print("CP13 v2.49: 4 Lost Journal GameTest methods defined; 17 CP13 total, none executed")
