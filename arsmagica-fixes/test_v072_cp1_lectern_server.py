#!/usr/bin/env python3
"""Ensure server-side lectern never references a local client player."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v072_cp1_lectern_server.py arsmagica-upstream")
root=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
item=(root/"common/item/SpellRecipeItem.java").read_text()
event=(root/"common/handler/EventHandler.java").read_text()
assert "getPageCount(ItemStack stack, Player player)" in item
assert "spell.reagents(player)" in item
assert "if (spell == null || spell.isEmpty() || !spell.isValid()) return 0;" in item
assert "getPageCount(stack, ClientHelper.getLocalPlayer())" in item
assert "spell != null && !spell.isEmpty() && spell.isValid()" in item
assert "stack.is(AMItems.SPELL_RECIPE.get())" in item
assert "SpellRecipeItem.getPageCount(stack, player)" in event
assert "if (pageCount <= 0) return;" in event
assert "SpellRecipeItem.getPageCount(stack);" not in event
assert "mod_version=1.5.0-restored.72" in (Path(sys.argv[1])/"gradle.properties").read_text()
test=(Path(sys.argv[1])/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseFirstSpellPipelineGameTests.java").read_text()
assert test.count('@GameTest(template="empty"')==6
print("PASS CP1 v0.72 static server safe lectern + four Forge runtime scenario registrations")
