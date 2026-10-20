#!/usr/bin/env python3
"""v0.43 regression tests for AM2 Place Block / Recall / Altar mechanics."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: test_v043_place_recall_altar.py arsmagica-upstream")
root = Path(sys.argv[1])
src = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
read = lambda part: (src / part).read_text(encoding="utf-8")

place = read("common/spell/component/PlaceBlock.java")
for needle in (
    "if (spellItem.isEmpty())",
    "player.isShiftKeyDown()",
    "getOrCreateTag().putString(KEY, id.toString())",
    "ResourceLocation.tryParse(encoded)",
    "ForgeRegistries.BLOCKS.containsKey(id)",
    "player.getInventory().items",
    "inventoryStack.getItem() == block.asItem()",
    "if (!level.hasChunkAt(hit.relative(target.getDirection())))",
    "new BlockPlaceContext(",
    "blockItem.place(context)",
    "return result.consumesAction()",
):
    assert needle in place, "Place Block lost behavior: " + needle
assert "level.setBlock(pos, block.defaultBlockState()" not in place
assert "inv.findSlotMatchingItem(itemStack)" not in place
assert "inv.getItem(" not in place and ".shrink(1)" not in place
assert place.index("if (level.isClientSide()) return SpellCastResult.SUCCESS;") < place.index("blockItem.place(context)")

recall = read("common/spell/component/Recall.java")
for needle in (
    "private static boolean destinationSafe(",
    "data.contains(DIMENSION, Tag.TAG_STRING)",
    "data.contains(X, Tag.TAG_INT)",
    "data.contains(Y, Tag.TAG_INT)",
    "data.contains(Z, Tag.TAG_INT)",
    "level.dimension().location().toString()",
    "level.hasChunkAt(pos)",
    "level.getWorldBorder().isWithinBounds(pos)",
    "level.noCollision(entity, destination)",
    "level.getFluidState(pos).is(FluidTags.LAVA)",
    "player.connection.teleport(x, y, z, player.getYRot(), player.getXRot())",
    "entity.fallDistance = 0;",
    "tag.putInt(X, mark.getX())",
    "tag.putString(DIMENSION, level.dimension().location().toString())",
    "if (stack.isEmpty() || !stack.hasTag())",
):
    assert needle in recall, "Recall lost behavior: " + needle
assert "target.moveTo(tag.getInt(X)" not in recall
assert recall.index("destinationSafe(entity, level, destination)") < recall.index("player.connection.teleport(")
assert recall.index("if (!level.isClientSide()) {") < recall.index("tag.putInt(X, mark.getX())")

altar = read("common/block/altar/AltarCoreBlockEntity.java")
for needle in (
    'CRAFTING_KEY = ArsMagicaAPI.MOD_ID + ":is_crafting"',
    "isCrafting = pTag.getBoolean(CRAFTING_KEY)",
    "tag.putBoolean(CRAFTING_KEY, isCrafting)",
    "tag.putInt(ALTAR_POWER_KEY, powerLevel)",
    "tag.putInt(REQUIRED_POWER_KEY, requiredPower)",
    "ISpellIngredient consumed = recipe.pollFirst()",
    "ISpellIngredient remainder = consumed.consume(level, blockPos)",
    "if (remainder != null) recipe.offerFirst(remainder)",
    "EclipseAltarConsumables.consumeStartRune(level, getBlockPos())",
    "EclipseAltarConsumables.consumeFinishParchment(level, getBlockPos())",
    "EclipseAltarBookLock.matches(eclipseCraftingBook, getBook())",
    "finishRecipe();",
    "if (recipe == null || (!isCrafting && recipe.isEmpty()))",
):
    assert needle in altar, "Altar progress persistence lost: " + needle
assert "Optional.ofNullable(recipe.poll())" not in altar
assert altar.index("if (remainder != null) recipe.offerFirst(remainder)") < altar.index("setChanged();", altar.index("ISpellIngredient remainder"))
assert "mod_version=1.5.0-restored.43" in (root / "gradle.properties").read_text(encoding="utf-8")
print("PASS v0.43: legitimate PlaceBlock items, safe Recall destinations and persistent altar crafting flag and preserved rune/parchment book lock")
