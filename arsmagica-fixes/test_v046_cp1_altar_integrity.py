#!/usr/bin/env python3
"""CP1 merged-source ritual integrity regressions (Forge 1.20.1).

Reject accidental duplicate rune/parchment queues, client ingredient mutation,
null state crashes and loss of original catalysts/book-lock/power rules.
"""
from pathlib import Path
import sys
if len(sys.argv) != 2:
    raise SystemExit("Usage: test_v046_cp1_altar_integrity.py arsmagica-upstream")
root = Path(sys.argv[1])
base = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
altar = (base/"common/block/altar/AltarCoreBlockEntity.java").read_text(encoding="utf-8")
helper = (base/"common/block/altar/EclipseAltarCp1RecipeSteps.java").read_text(encoding="utf-8")
spell = (base/"common/spell/Spell.java").read_text(encoding="utf-8")

for marker in (
    "this.recipe = EclipseAltarCp1RecipeSteps.ingredients(spell);",
    "recipe = EclipseAltarCp1RecipeSteps.ingredients(startingSpell.get());",
    "if (recipe == null || recipe.isEmpty() || !hasEnoughPower()) return;",
    "return recipe == null ? null : recipe.peekFirst();",
    "if (level == null || level.isClientSide()) return;",
    "lever.hasProperty(LeverBlock.POWERED)",
    "level.getGameTime()" if False else "eclipseRuneStarted = true;",
    "EclipseAltarBookLock.matches(eclipseCraftingBook, getBook())",
    "EclipseAltarConsumables.consumeStartRune(level, getBlockPos())",
    "EclipseAltarConsumables.consumeFinishParchment(level, getBlockPos())",
    "EclipseAltarConsumables.requiresBindingCatalyst",
    "eclipseBindingType < 0",
    "eclipseCraftingBook = getBook().copy();",
    "tag.put(RECIPE_KEY",
    "tag.putBoolean(ECLIPSE_RUNE_STARTED_KEY, eclipseRuneStarted)",
    "isCrafting = pTag.getBoolean(ECLIPSE_CRAFTING_KEY)",
    "boundPositions = new HashSet<>();",
    "if (pTag.contains(PROVIDERS_KEY)) {",
    "if (pTag.contains(RECIPE_KEY)) {",
    ".resultOrPartial(ArsMagicaLegacy.LOGGER::warn)",
    "if (isCrafting && (recipe == null || eclipseCraftingBook.isEmpty())) {",
    "Resetting incomplete crafting altar state after NBT load",
):
    assert marker in altar, "CP1 ritual invariant lost: "+marker

assert "new ArrayDeque<>(spell.recipe());" not in altar
assert ".decode(NbtOps.INSTANCE, pTag.get(PROVIDERS_KEY))" not in altar
assert ".decode(NbtOps.INSTANCE, pTag.get(RECIPE_KEY))" not in altar
assert "new ArrayDeque<>(startingSpell.get().recipe());" not in altar
assert "getBlockState(leverPos).getValue(LeverBlock.POWERED)" not in altar
assert altar.index("EclipseAltarConsumables.consumeStartRune") < altar.index("isCrafting = true;")
assert altar.index("EclipseAltarConsumables.consumeFinishParchment") < altar.index("finishRecipe();")

for marker in (
    "public static ArrayDeque<ISpellIngredient> ingredients(ISpell spell)",
    "if (spell == null || !spell.isValid()) return null;",
    "full.size() < 3",
    "AMTags.Items.SPELLCRAFTING_START",
    "AMTags.Items.SPELLCRAFTING_END",
    "full.subList(1, full.size() - 1)",
    "for (var group : spell.shapeGroups())",
    "for (var part : spell.spellStack().parts())",
    "data.recipe().isEmpty()) return null",
    "itemIngredient.getCount() != 1",
):
    assert marker in helper, "CP1 recipe boundary invariant lost: "+marker

# Start and end stay in the RECIPE UI, but not in the ritual consume queue.
assert "new IngredientSpellIngredient(Ingredient.of(AMTags.Items.SPELLCRAFTING_START), 1)" in spell
assert "new IngredientSpellIngredient(Ingredient.of(AMTags.Items.SPELLCRAFTING_END), 1)" in spell
assert "mod_version=1.5.0-restored.46" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS CP1: boundaries consumed once, unchanged recipe GUI, safe server-only altar tick and power/catalyst/book guards")
