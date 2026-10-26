#!/usr/bin/env python3
"""Forge GameTests: recognize only the real Ars Magica Compendium item."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v071_occulus_compendium_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCompendiumProgressionGameTests.java"
if path.exists():raise RuntimeError("v0.71 GameTests already exist")
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.MagicHelper;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** Server GameTests for original book identity. No fake-player network connection. */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCompendiumProgressionGameTests {
    @GameTest(template="empty", batch="eclipse_compendium")
    public static void canonicalArcaneCompendiumMatches(GameTestHelper helper) {
        ItemStack book=ArsMagicaAPI.get().getBookStack();
        if (book.isEmpty() || !MagicHelper.isArcaneCompendium(book.copy())) {
            helper.fail("Real Patchouli Arcane Compendium must be recognized");
            return;
        }
        helper.succeed();
    }

    @GameTest(template="empty", batch="eclipse_compendium")
    public static void compendiumAllowsAdditionalDisplayNbt(GameTestHelper helper) {
        ItemStack book=ArsMagicaAPI.get().getBookStack().copy();
        if(book.isEmpty()){helper.fail("Arcane Compendium unavailable");return;}
        book.getOrCreateTag().putString("eclipse_user_metadata","unrelated");
        if(!MagicHelper.isArcaneCompendium(book)){
            helper.fail("Additional non-identity NBT must not prevent magic unlock");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty", batch="eclipse_compendium")
    public static void ordinaryBooksDoNotUnlockMagic(GameTestHelper helper) {
        if(MagicHelper.isArcaneCompendium(new ItemStack(Items.BOOK))
            || MagicHelper.isArcaneCompendium(new ItemStack(Items.WRITABLE_BOOK))
            || MagicHelper.isArcaneCompendium(ItemStack.EMPTY)){
            helper.fail("Non-compendium books bypass magic progression");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty", batch="eclipse_compendium")
    public static void strippedBookTagCannotUnlockMagic(GameTestHelper helper) {
        ItemStack book=ArsMagicaAPI.get().getBookStack().copy();
        if(book.isEmpty()){helper.fail("Arcane Compendium unavailable");return;}
        book.setTag(new net.minecraft.nbt.CompoundTag());
        if(MagicHelper.isArcaneCompendium(book)){
            helper.fail("Patchouli book without its ID tag bypassed progression");return;
        }
        helper.succeed();
    }
}
""",encoding="utf-8")
print("PASS v0.71: four Forge tests registered for Compendium matching, NBT and anti-bypass")
