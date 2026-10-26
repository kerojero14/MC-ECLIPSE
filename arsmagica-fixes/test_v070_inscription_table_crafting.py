#!/usr/bin/env python3
"""Regression checks for v0.70 Inscription Table spell-writing integration."""
from pathlib import Path
import re
import sys
if len(sys.argv) != 2:
    raise SystemExit("Usage: test_v070_inscription_table_crafting.py arsmagica-upstream")
root = Path(sys.argv[1])
src = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def read(path):
    return (src / path).read_text(encoding="utf-8")
menu = read("common/block/inscriptiontable/InscriptionTableMenu.java")
entity = read("common/block/inscriptiontable/InscriptionTableBlockEntity.java")
screen = read("client/gui/inscriptiontable/InscriptionTableScreen.java")
sync = read("network/InscriptionTableSyncPacket.java")
creative = read("network/InscriptionTableCreateSpellPacket.java")
assert 'table.saveRecipe(stack).orElse(stack.copy())' in menu
assert 'if (!moveItemStackTo(result, 1, 37, false) || !result.isEmpty())' in menu
assert 'slot.set(ItemStack.EMPTY);' in menu and 'return originalStack;' in menu
assert 'table.getSpellRecipe() == null || !table.getSpellRecipe().isValid()' in menu
assert 'public boolean isFor(InscriptionTableBlockEntity candidate)' in menu
assert 'tableSlot.getItem().isEmpty() && tableSlot.mayPlace(stack)' in menu
assert 'if (spell == null || spell.isEmpty() || !spell.isValid()) return Optional.of(stack);' in entity
assert 'return Optional.of(makeRecipe(' in entity
assert 'stack = pStack;\n        setChanged();' in entity
assert 'if (isHovering(recipeSlot.x, recipeSlot.y, 16, 16, pMouseX, pMouseY))' in screen
assert '            area.drop(part, mouseX, mouseY);\n            // Persist drag-and-drop changes without requiring a GUI close.\n            sync();' in screen
assert 'InscriptionTableSyncPacket(table.getBlockPos(), name, spell)' in menu
for packet in (sync, creative):
    # v0.36's already-layered guards use sender+getTablePos and must never
    # be downgraded to the unpatched upstream packet.
    old_guard = ('player.containerMenu instanceof InscriptionTableMenu menu' in packet
                and 'menu.isFor(table) || !menu.stillValid(player)' in packet)
    layered_guard = ('sender.containerMenu instanceof com.github.minecraftschurlimods.arsmagicalegacy.common.block.inscriptiontable.InscriptionTableMenu menu' in packet
                    and 'menu.stillValid(sender)' in packet
                    and 'menu.getTablePos().equals(' in packet)
    assert old_guard or layered_guard
assert '!player.isCreative()' in creative or '!sender.isCreative()' in creative
assert ('table.getSpellRecipe() == null || !table.getSpellRecipe().isValid()' in creative
        or 'table.getSpellRecipe() != null && table.getSpellRecipe().isValid()' in creative)
assert 'V36_SERVER_DRAFT_GATE' in sync and 'skillHelper.knows(sender' in sync
assert 'mod_version=1.5.0-restored.70' in (root / 'gradle.properties').read_text(encoding='utf-8')
print("PASS v0.70 CP1: recipe written before insertion, no shift-click bypass, early sync, secure creative path")
