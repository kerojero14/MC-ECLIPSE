#!/usr/bin/env python3
"""v0.72 CP1 parity: original AM2 clears inscription after written book removed.

Finalizes both normal and Shift-click output without losing a book when the
player inventory is full; reloads existing Spell Recipe items and resets the
client grammar so closing the GUI cannot replay the just-written spell.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v072b_cp1_inscription_finalization.py arsmagica-upstream")
root=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def once(path,old,new):
    file=root/path
    s=file.read_text(encoding="utf-8")
    if s.count(old)!=1:
        raise RuntimeError(f"v0.72b source drift {path}: {s.count(old)} copies {old[:90]!r}")
    file.write_text(s.replace(old,new,1),encoding="utf-8")

menu="common/block/inscriptiontable/InscriptionTableMenu.java"
once(menu,
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;""",
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;""")
once(menu,
"""                ItemStack result = stack.getItem() instanceof ISpellItem
                        ? stack.copy() : table.saveRecipe(stack).orElse(stack.copy());""",
"""                ItemStack result = (stack.getItem() instanceof ISpellItem
                        || stack.is(AMItems.SPELL_RECIPE.get()))
                        ? stack.copy() : table.saveRecipe(stack).orElse(stack.copy());
                boolean writtenNow = result.is(AMItems.SPELL_RECIPE.get())
                        && table.getSpellRecipe() != null && table.getSpellRecipe().isValid();""")
once(menu,
"""                slot.set(ItemStack.EMPTY);
                slot.setChanged();
                return originalStack;""",
"""                slot.set(ItemStack.EMPTY);
                slot.setChanged();
                // AM2 original clears grammar and name after completing the book.
                if (writtenNow) table.onSync(null, null);
                return originalStack;""")
once(menu,
"""            return super.tryRemove(p_150642_, p_150643_, player).flatMap(stack -> stack.getItem() instanceof ISpellItem ? Optional.of(stack) : table.saveRecipe(stack));""",
"""            return super.tryRemove(p_150642_, p_150643_, player).flatMap(stack -> {
                if (stack.is(AMItems.SPELL_RECIPE.get()) || stack.getItem() instanceof ISpellItem) {
                    table.onSync(null,null);
                    return Optional.of(stack);
                }
                Optional<ItemStack> result = table.saveRecipe(stack);
                if (result.isPresent() && result.get().is(AMItems.SPELL_RECIPE.get())) {
                    table.onSync(null,null);
                }
                return result;
            });""")
once(menu,
"""        public void set(ItemStack stack) {
            super.set(stack);
            if (stack.getItem() instanceof ISpellItem) {
                var helper = ArsMagicaAPI.get().getSpellHelper();
                ISpell spell = helper.getSpell(stack);
                table.onSync(helper.getSpellName(stack).orElse(Component.empty()), spell.isEmpty() ? null : spell);
            }
        }""",
"""        public void set(ItemStack stack) {
            // Populate spell data BEFORE super.set triggers the screen callback.
            // A written recipe is SpellRecipeItem, not an ISpellItem.
            if (stack.is(AMItems.SPELL_RECIPE.get()) || stack.getItem() instanceof ISpellItem) {
                var helper = ArsMagicaAPI.get().getSpellHelper();
                ISpell spell = helper.getSpell(stack);
                table.onSync(helper.getSpellName(stack).orElse(Component.empty()), spell.isEmpty() ? null : spell);
            }
            super.set(stack);
        }""")

screen="client/gui/inscriptiontable/InscriptionTableScreen.java"
once(screen,
"""    private ShapeGroupListArea shapeGroupArea;""",
"""    private ShapeGroupListArea shapeGroupArea;
    private boolean hadBook;
    private boolean writtenBookTaken;""")
once(screen,
"""    public static void onSlotChanged() {
        if (Minecraft.getInstance().screen instanceof InscriptionTableScreen screen) {
            screen.sync();
            if (screen.menu.getSlot(0).getItem().getItem() instanceof ISpellItem) {
                screen.menu.getSpellRecipe().ifPresent(screen::existingRecipe);
            }
        }
    }""",
"""    public static void onSlotChanged() {
        if (!(Minecraft.getInstance().screen instanceof InscriptionTableScreen screen)) return;
        ItemStack book = screen.menu.getSlot(0).getItem();
        if (book.isEmpty()) {
            if (screen.hadBook && screen.menu.getSpellRecipe()
                    .filter(ISpell::isValid).isPresent()) {
                // The server clears its data after success, and the client
                // must not re-send the old contents on close or next click.
                screen.clearEditorAfterWriting();
                screen.writtenBookTaken = true;
            }
            screen.hadBook = false;
            return;
        }
        screen.hadBook = true;
        screen.writtenBookTaken = false;
        if (book.getItem() instanceof ISpellItem
                || book.is(com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems.SPELL_RECIPE.get())) {
            screen.menu.getSpellRecipe().ifPresent(screen::existingRecipe);
            screen.menu.getSpellName().ifPresent(screen::existingName);
        } else {
            screen.sync();
        }
    }""")
once(screen,
"""import net.minecraft.resources.ResourceLocation;""",
"""import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;""")
once(screen,
"""        menu.getSpellRecipe().ifPresent(this::existingRecipe);
        menu.getSpellName().ifPresent(this::existingName);
        setDragged(null);""",
"""        menu.getSpellRecipe().ifPresent(this::existingRecipe);
        menu.getSpellName().ifPresent(this::existingName);
        hadBook = menu.getSlot(0).hasItem();
        setDragged(null);""")
once(screen,
"""    public void onClose() {
        sync();
        super.onClose();
    }""",
"""    public void onClose() {
        if (!writtenBookTaken) sync();
        super.onClose();
    }""")
once(screen,
"""    private void existingRecipe(ISpell spell) {
        SpellPartDraggable.Key<Integer> colorKey = SpellPartDraggable.Key.get("color");""",
"""    private void clearEditorAfterWriting() {
        if (spellGrammarArea != null) spellGrammarArea.getAll().clear();
        if (shapeGroupArea != null) {
            for (ShapeGroupArea group : shapeGroupArea.getShapeGroups())
                group.getAll().clear();
            shapeGroupArea.setLocks();
        }
        if (nameBar != null) nameBar.setValue("");
    }

    private void existingRecipe(ISpell spell) {
        clearEditorAfterWriting();
        SpellPartDraggable.Key<Integer> colorKey = SpellPartDraggable.Key.get("color");""")
print("PASS v0.72b: original inscription book finalization, success-only state reset, existing-recipe load, anti-stale client sync")
