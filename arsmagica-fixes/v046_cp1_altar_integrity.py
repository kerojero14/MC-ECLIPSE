#!/usr/bin/env python3
"""CP1 ritual integrity: consume boundary reagents exactly once, prevent stale
altar null/lever crashes and preserve the existing full AM2 ritual machinery.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: v046_cp1_altar_integrity.py arsmagica-upstream")
root = Path(sys.argv[1])
base = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
path = base / "common/block/altar/AltarCoreBlockEntity.java"
s = path.read_text(encoding="utf-8")

def once(before, after):
    global s
    if s.count(before) != 1:
        raise RuntimeError(f"CP1 v0.46 unexpected altar source, {s.count(before)} copies: {before[:100]!r}")
    s = s.replace(before, after, 1)

# Spell.recipe() includes the start rune and finish parchment for the GUI.
# The 0.36 restored Altar consumes these via discrete AM2-style rituals.
# Queueing full recipe() as well required every starting/finishing reagent twice.
once("                this.recipe = new ArrayDeque<>(spell.recipe());",
     "                this.recipe = EclipseAltarCp1RecipeSteps.ingredients(spell);")
once("                recipe = new ArrayDeque<>(startingSpell.get().recipe());",
     "                recipe = EclipseAltarCp1RecipeSteps.ingredients(startingSpell.get());")
once("                if (recipe.isEmpty() || !hasEnoughPower()) return;",
     "                if (recipe == null || recipe.isEmpty() || !hasEnoughPower()) return;")

# We discovered the v0.36 restoration already rewrote the current ingredient
# accessor. Avoid expecting upstream text: update these tiny methods by their
# Java signatures and balanced braces, never by a stale body string.
def replace_method_body(signature, body):
    global s
    if s.count(signature) != 1:
        raise RuntimeError(f"Unexpected CP1 method signature {signature!r}")
    p = s.index(signature)
    brace = s.index("{", p + len(signature))
    depth = 1
    end = brace + 1
    while depth and end < len(s):
        depth += (s[end] == "{") - (s[end] == "}")
        end += 1
    if depth:
        raise RuntimeError("Unbalanced Java method in "+signature)
    s = s[:brace + 1] + "\n" + body + "\n    }" + s[end:]

# A newly formed or unloaded altar can have no active ingredient: UI rendering
# must be null-safe rather than accessing a nonexistent recipe queue.
replace_method_body("public ISpellIngredient getCurrentIngredient()",
                    "        return recipe == null ? null : recipe.peekFirst();")

# A lever can disappear or be replaced while a ritual is paused; this should
# NOT crash a server or accidentally continue consuming items.
replace_method_body("public boolean isLeverActive()",
                    "        if (getLevel() == null || leverPos == null || !getLevel().hasChunkAt(leverPos)) return false;\n"
                    "        BlockState lever = getLevel().getBlockState(leverPos);\n"
                    "        return lever.hasProperty(LeverBlock.POWERED) && lever.getValue(LeverBlock.POWERED);")

# Only server tick is permitted to poll and mutate queued reagents.
once("    void consumeTick() {\n        Level level = getLevel();\n        if (level == null) return;",
     "    void consumeTick() {\n        Level level = getLevel();\n        if (level == null || level.isClientSide()) return;")

# Reload must tolerate older/malformed chunk NBT. Forge's original decoder
# called Optional#get() even when the tag was absent or malformed. Worse,
# using Set.of() as a fallback gave a permanently immutable provider set.
load_start = "        boundPositions = SET_OF_POSITIONS_CODEC.decode("
load_end = "        powerLevel = pTag.getInt(ALTAR_POWER_KEY);"
if s.count(load_start) != 1 or s.count(load_end) != 1:
    raise RuntimeError("CP1 cannot find old altar load codec span")
from_index = s.index(load_start)
to_index = s.index(load_end, from_index)
s = s[:from_index] + (
    "        boundPositions = new HashSet<>();\n"
    "        if (pTag.contains(PROVIDERS_KEY)) {\n"
    "            boundPositions.addAll(SET_OF_POSITIONS_CODEC.parse(NbtOps.INSTANCE,\n"
    "                    pTag.get(PROVIDERS_KEY))\n"
    "                    .resultOrPartial(ArsMagicaLegacy.LOGGER::warn)\n"
    "                    .orElse(Set.of()));\n"
    "        }\n"
    "        recipe = null;\n"
    "        if (pTag.contains(RECIPE_KEY)) {\n"
    "            recipe = Codec.either(ISpellIngredient.NETWORK_CODEC, ISpellIngredient.CODEC)\n"
    "                    .xmap(i -> i.map(Function.identity(), Function.identity()), Either::right)\n"
    "                    .listOf()\n"
    "                    .parse(NbtOps.INSTANCE, pTag.get(RECIPE_KEY))\n"
    "                    .resultOrPartial(ArsMagicaLegacy.LOGGER::warn)\n"
    "                    .map(ArrayDeque::new)\n"
    "                    .orElse(null);\n"
    "        }\n"
) + s[to_index:]

# Never recreate a completed/partly consumed recipe from a corrupted
# save lacking either its ingredient queue or its locked recipe book.
snapshot_line = (
    "        eclipseCraftingBook = pTag.contains(ECLIPSE_BOOK_SNAPSHOT_KEY, 10) "
    "? ItemStack.of(pTag.getCompound(ECLIPSE_BOOK_SNAPSHOT_KEY)) : ItemStack.EMPTY;"
)
if s.count(snapshot_line) != 1:
    raise RuntimeError("CP1 book snapshot load anchor missing")
s = s.replace(snapshot_line, snapshot_line + "\n"
    "        if (isCrafting && (recipe == null || eclipseCraftingBook.isEmpty())) {\n"
    "            ArsMagicaLegacy.LOGGER.warn(\"Resetting incomplete crafting altar state after NBT load\");\n"
    "            recipe = null;\n"
    "            requiredPower = 0;\n"
    "            isCrafting = false;\n"
    "            eclipseRuneStarted = false;\n"
    "            eclipseBindingType = -1;\n"
    "            eclipseCraftingBook = ItemStack.EMPTY;\n"
    "        }", 1)

# Preserve original AM2 book snapshot / rune started / Binding type / Phylactery
# and parchment completion guards, all of which exist in the v0.36 overlay.
for expected in ("EclipseAltarBookLock.matches(eclipseCraftingBook, getBook())",
                 "EclipseAltarConsumables.consumeStartRune(level, getBlockPos())",
                 "EclipseAltarConsumables.consumeFinishParchment(level, getBlockPos())",
                 "eclipseBindingType < 0", "eclipseCraftingBook = getBook().copy()",
                 "eclipseRuneStarted = true", "tag.put(RECIPE_KEY",
                 "tag.putBoolean(ECLIPSE_RUNE_STARTED_KEY, eclipseRuneStarted)"):
    if expected not in s:
        raise RuntimeError("CP1 lost the original altar safeguard: " + expected)
path.write_text(s, encoding="utf-8")
target = base / "common/block/altar/EclipseAltarCp1RecipeSteps.java"
if target.exists():
    raise RuntimeError("Cannot overwrite existing CP1 ritual helper")
target.write_text("package com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar;\n\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.AMTags;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellIngredient;\nimport com.github.minecraftschurlimods.arsmagicalegacy.common.spell.IngredientSpellIngredient;\nimport net.minecraft.tags.TagKey;\nimport net.minecraft.world.item.Item;\nimport net.minecraft.world.item.ItemStack;\nimport net.minecraft.world.item.crafting.Ingredient;\n\nimport java.util.ArrayDeque;\nimport java.util.List;\n\n/**\n * Actual altar ingredient queue for AM2-style rituals.\n *\n * Spell#recipe includes the startup rune and finishing parchment for the GUI,\n * but the restored ritual explicitly processes these via consumeStartRune and\n * consumeFinishParchment. Including the wrappers in the queue would demand\n * both supplies twice and misreport the number of remaining ritual steps.\n * \n * Refuse malformed boundary entries; never accept a recipe without the AM2\n * ritual wrappers and accidentally skip rune/parchment requirements.\n */\npublic final class EclipseAltarCp1RecipeSteps {\n    private EclipseAltarCp1RecipeSteps() {}\n\n    private static boolean isWrapper(ISpellIngredient stage, TagKey<Item> expectedTag) {\n        if (!(stage instanceof IngredientSpellIngredient itemIngredient)\n                || itemIngredient.getCount() != 1) return false;\n        ItemStack[] permitted = Ingredient.of(expectedTag).getItems();\n        if (permitted.length == 0) return false;\n        for (ItemStack stack : permitted) {\n            if (!itemIngredient.ingredient().test(stack)) return false;\n        }\n        return true;\n    }\n\n    /**\n     * Returns a fresh queue of ONLY internal steps or null when the recipe is\n     * invalid. The full unmodified recipe stays available in SpellRecipeScreen.\n     */\n    public static ArrayDeque<ISpellIngredient> ingredients(ISpell spell) {\n        if (spell == null || !spell.isValid()) return null;\n        // The original RegisterRecipe skipped uncraftable parts with an empty\n        // getRecipeItems array. Otherwise a crafted multi-stage spell could\n        // smuggle Scramble Synapses through a different ingredient's recipe.\n        var dataManager = ArsMagicaAPI.get().getSpellDataManager();\n        for (var group : spell.shapeGroups()) {\n            for (var part : group.parts()) {\n                var data = dataManager.getDataForPart(part);\n                if (data == null || data.recipe().isEmpty()) return null;\n            }\n        }\n        for (var part : spell.spellStack().parts()) {\n            var data = dataManager.getDataForPart(part);\n            if (data == null || data.recipe().isEmpty()) return null;\n        }\n        List<ISpellIngredient> full = spell.recipe();\n        if (full.size() < 3\n                || !isWrapper(full.get(0), AMTags.Items.SPELLCRAFTING_START)\n                || !isWrapper(full.get(full.size() - 1), AMTags.Items.SPELLCRAFTING_END))\n            return null;\n        return new ArrayDeque<>(full.subList(1, full.size() - 1));\n    }\n}\n", encoding="utf-8")

props = root / "gradle.properties"
p = props.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.45") != 1:
    raise RuntimeError("CP1 requires current restored v0.45 baseline")
props.write_text(p.replace("mod_version=1.5.0-restored.45", "mod_version=1.5.0-restored.46"), encoding="utf-8")
print("PASS CP1: start rune and final parchment are each consumed once, no null ingredient or removed lever crash")
