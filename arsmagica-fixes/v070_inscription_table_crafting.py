#!/usr/bin/env python3
"""v0.70 CP1 – write actual spell recipes from the Inscription Table.

Targets the pinned Minecraft 1.20.1 Forge source AFTER v0.69.
In survival, a Book & Quill removed from a valid inscription must turn into
one Spell Recipe on both normal click and shift-click, with no item duplication.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: v070_inscription_table_crafting.py arsmagica-upstream")
root = Path(sys.argv[1])
src = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def edit(relative, before, after):
    path = src / relative
    text = path.read_text(encoding="utf-8")
    if text.count(before) != 1:
        # The v0.36 overlay already implements some exact v0.70 safety fixes.
        # Accept exact postconditions instead of aborting on a harmless
        # already-applied change, but never silently skip different behavior.
        if text.count(after) == 1:
            print(f"PASS v0.70 already applied in earlier source layer: {relative}")
            return
        if (relative == "network/InscriptionTableSyncPacket.java"
                and "V36_SERVER_DRAFT_GATE" in text
                and "menu.getTablePos().equals(blockPos)" in text
                and "skillHelper.knows(sender" in text
                and "table.onSync(" in text):
            # v0.36 already implemented a stricter same-menu/learned-skill
            # draft validator. Do NOT replace it with weaker v0.70 code.
            print("PASS v0.70 preserving stronger v0.36 Inscription Sync guard")
            return
        if (relative == "network/InscriptionTableCreateSpellPacket.java"
                and "!sender.isCreative()" in text
                and "menu.getTablePos().equals(pos)" in text):
            old_call = "            if (sender.level().getBlockEntity(pos) instanceof InscriptionTableBlockEntity table) {\\n                table.createSpell(sender);\\n            }"
            # Decode escaped newlines to exact Java source text.
            old_call = old_call.replace("\\\\n", "\\n")
            new_call = "            if (sender.level().getBlockEntity(pos) instanceof InscriptionTableBlockEntity table\\n                    && table.getSpellRecipe() != null && table.getSpellRecipe().isValid()) {\\n                table.createSpell(sender);\\n            }"
            new_call = new_call.replace("\\\\n", "\\n")
            if text.count(old_call) != 1:
                raise RuntimeError("v0.70 layered creative packet guard changed")
            path.write_text(text.replace(old_call, new_call, 1), encoding="utf-8")
            print("PASS v0.70 preserved v0.36 creative menu security and added valid-recipe gate")
            return
        raise RuntimeError(f"v0.70 source drift ({relative}): expected one before or after anchor, got before={text.count(before)}, after={text.count(after)}: {before[:100]}")
    path.write_text(text.replace(before, after, 1), encoding="utf-8")

menu = "common/block/inscriptiontable/InscriptionTableMenu.java"
edit(menu, """            if (pIndex == 0) {
                if (!moveItemStackTo(stack, 1, 37, false)) return ItemStack.EMPTY;
            } else if (pIndex > 0 && pIndex < 10) {
                // V36_QUICKMOVE: moving into an empty inscription slot must not
                // also fall through to a player inventory transfer.
                if (tableSlot.getItem().isEmpty() && tableSlot.mayPlace(stack)) {
                    if (!moveItemStackTo(stack, 0, 1, false)) return ItemStack.EMPTY;
                } else if (!moveItemStackTo(stack, 10, slots.size(), false)) return ItemStack.EMPTY;
            } else if (pIndex > 9 && pIndex < slots.size()) {
                if (tableSlot.getItem().isEmpty() && tableSlot.mayPlace(stack)) {
                    if (!moveItemStackTo(stack, 0, 1, false)) return ItemStack.EMPTY;
                } else if (!moveItemStackTo(stack, 1, 10, true)) return ItemStack.EMPTY;
            }""", """            if (pIndex == 0) {
                // Vanilla shift-click never calls Slot.tryRemove(), so write the
                // recipe BEFORE inserting it in the player's inventory.
                // Only clear the input if the complete one-item output moved.
                ItemStack result = stack.getItem() instanceof ISpellItem
                        ? stack.copy() : table.saveRecipe(stack).orElse(stack.copy());
                if (!moveItemStackTo(result, 1, 37, false) || !result.isEmpty()) {
                    return ItemStack.EMPTY;
                }
                slot.set(ItemStack.EMPTY);
                slot.setChanged();
                return originalStack;
            } else if (pIndex > 0 && pIndex < 10) {
                if (tableSlot.getItem().isEmpty() && tableSlot.mayPlace(stack)) {
                    if (!moveItemStackTo(stack, 0, 1, false)) return ItemStack.EMPTY;
                } else if (!moveItemStackTo(stack, 10, slots.size(), false)) {
                    return ItemStack.EMPTY;
                }
            } else if (pIndex > 9 && pIndex < slots.size()) {
                if (tableSlot.getItem().isEmpty() && tableSlot.mayPlace(stack)) {
                    if (!moveItemStackTo(stack, 0, 1, false)) return ItemStack.EMPTY;
                } else if (!moveItemStackTo(stack, 1, 10, true)) {
                    return ItemStack.EMPTY;
                }
            }""")
edit(menu,
"""    @Override
    public boolean stillValid(Player player) {
        return table.stillValid(player);
    }""",
"""    @Override
    public boolean stillValid(Player player) {
        return table.stillValid(player);
    }

    /** Reject packets targeting another player's or another table's menu. */
    public boolean isFor(InscriptionTableBlockEntity candidate) {
        return table == candidate;
    }""")
edit(menu,
"""            if (table.getSpellRecipe() != null && !table.getSpellRecipe().isValid()) return super.tryRemove(p_150642_, p_150643_, player);""",
"""            // With no valid inscription, the player must still be able to
            // retrieve an ordinary Book & Quill instead of getting stuck.
            if (table.getSpellRecipe() == null || !table.getSpellRecipe().isValid())
                return super.tryRemove(p_150642_, p_150643_, player);""")

be = "common/block/inscriptiontable/InscriptionTableBlockEntity.java"
edit(be,
"""        return Optional.ofNullable(getSpellRecipe()).map(spell -> spell.isEmpty() ? stack : makeRecipe(Objects.requireNonNullElseGet(spellName, () -> Component.translatable(TranslationConstants.SPELL_RECIPE_TITLE)), spell));""",
"""        ISpell spell = getSpellRecipe();
        // Never turn an incomplete inscription into an invalid Spell Recipe.
        // Always allow players to retrieve their original book.
        if (spell == null || spell.isEmpty() || !spell.isValid()) return Optional.of(stack);
        if (stack.getItem() instanceof com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellItem)
            return Optional.of(stack);
        return Optional.of(makeRecipe(
                Objects.requireNonNullElseGet(spellName, () -> Component.translatable(TranslationConstants.SPELL_RECIPE_TITLE)),
                spell));""")
edit(be,
"""    public void setItem(int pIndex, ItemStack pStack) {
        stack = pStack;
    }""",
"""    public void setItem(int pIndex, ItemStack pStack) {
        if (pIndex != 0) return;
        stack = pStack;
        setChanged();
    }""")
edit(be,
"""    public ItemStack removeItem(int pIndex, int pCount) {
        return pIndex == 0 ? stack.split(pCount) : ItemStack.EMPTY;
    }""",
"""    public ItemStack removeItem(int pIndex, int pCount) {
        if (pIndex != 0) return ItemStack.EMPTY;
        ItemStack removed = stack.split(pCount);
        if (!removed.isEmpty()) setChanged();
        return removed;
    }""")
edit(be,
"""            stack = ItemStack.EMPTY;
            return itemstack;""",
"""            stack = ItemStack.EMPTY;
            setChanged();
            return itemstack;""")
edit(be,
"""    public void clearContent() {
        stack = ItemStack.EMPTY;
    }""",
"""    public void clearContent() {
        stack = ItemStack.EMPTY;
        setChanged();
    }""")

screen = "client/gui/inscriptiontable/InscriptionTableScreen.java"
edit(screen,
"""        if (hoveredElement == null) {
            return super.mouseClicked(pMouseX, pMouseY, pButton);
        }""",
"""        if (hoveredElement == null) {
            // Transmit the current grammar/name BEFORE the vanilla slot-click
            // packet. Without this, the server may remove the book before it
            // has the edited spell and return an unwritten Book & Quill.
            var recipeSlot = menu.getSlot(0);
            if (isHovering(recipeSlot.x, recipeSlot.y, 16, 16, pMouseX, pMouseY)) {
                sync();
            }
            return super.mouseClicked(pMouseX, pMouseY, pButton);
        }""")
edit(screen,
"""        if (area != null && part != null && area.canDrop(part, mouseX, mouseY)) {
            area.drop(part, mouseX, mouseY);
        }
        setDragged(null);""",
"""        if (area != null && part != null && area.canDrop(part, mouseX, mouseY)) {
            area.drop(part, mouseX, mouseY);
            // Persist drag-and-drop changes without requiring a GUI close.
            sync();
        }
        setDragged(null);""")

sync = "network/InscriptionTableSyncPacket.java"
edit(sync,
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableBlockEntity;""",
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableMenu;
import net.minecraft.server.level.ServerPlayer;""")
edit(sync,
"""        context.enqueueWork(() -> ((InscriptionTableBlockEntity) context.getSender().level().getBlockEntity(blockPos)).onSync(name.getString().length() == 0 ? null : name, spell));""",
"""        context.enqueueWork(() -> {
            ServerPlayer player = context.getSender();
            if (player == null || !(player.containerMenu instanceof InscriptionTableMenu menu)) return;
            if (!(player.level().getBlockEntity(blockPos) instanceof InscriptionTableBlockEntity table)) return;
            if (!menu.isFor(table) || !menu.stillValid(player)) return;
            table.onSync(name == null || name.getString().isEmpty() ? null : name, spell);
        });""")

create = "network/InscriptionTableCreateSpellPacket.java"
edit(create,
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableBlockEntity;""",
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableMenu;
import net.minecraft.server.level.ServerPlayer;""")
edit(create,
"""        context.enqueueWork(() -> ((InscriptionTableBlockEntity) context.getSender().level().getBlockEntity(pos)).createSpell(context.getSender()));""",
"""        context.enqueueWork(() -> {
            ServerPlayer player = context.getSender();
            // Direct spell creation is Creative-only; Survival must use the
            // written recipe, Lectern, Etherium and Crafting Altar.
            if (player == null || !player.isCreative() || !(player.containerMenu instanceof InscriptionTableMenu menu))
                return;
            if (!(player.level().getBlockEntity(pos) instanceof InscriptionTableBlockEntity table)) return;
            if (!menu.isFor(table) || !menu.stillValid(player)) return;
            if (table.getSpellRecipe() == null || !table.getSpellRecipe().isValid()) return;
            table.createSpell(player);
        });""")

properties = root / "gradle.properties"
text = properties.read_text(encoding="utf-8")
old_version = "mod_version=1.5.0-restored.69"
if text.count(old_version) != 1:
    raise RuntimeError("v0.70 expects the stacked v0.69 checkout")
properties.write_text(text.replace(old_version, "mod_version=1.5.0-restored.70"), encoding="utf-8")
print("PASS v0.70: valid inscription -> one written Spell Recipe (normal + shift-click), early GUI sync, no book trap, remote packet guard")
