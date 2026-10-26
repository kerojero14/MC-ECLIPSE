#!/usr/bin/env python3
"""v0.72b static test for faithful original inscription-table finalization."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v072b_cp1_inscription_finalization.py arsmagica-upstream")
root=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
menu=(root/"common/block/inscriptiontable/InscriptionTableMenu.java").read_text()
screen=(root/"client/gui/inscriptiontable/InscriptionTableScreen.java").read_text()
for fragment in ("boolean writtenNow = result.is(AMItems.SPELL_RECIPE.get())",
    "if (writtenNow) table.onSync(null, null);",
    "if (stack.is(AMItems.SPELL_RECIPE.get()) || stack.getItem() instanceof ISpellItem)",
    "table.onSync(null,null);","Optional<ItemStack> result = table.saveRecipe(stack);"):
    assert fragment in menu,fragment
assert "if (!moveItemStackTo(result, 1, 37, false) || !result.isEmpty())" in menu
assert "private boolean writtenBookTaken;" in screen
assert "screen.clearEditorAfterWriting();" in screen
assert "if (!writtenBookTaken) sync();" in screen
assert "private void existingRecipe(ISpell spell) {\n        clearEditorAfterWriting();" in screen
print("PASS v0.72b writes one book, keeps full-inventory source, resets old grammar and prevents stale close sync")
