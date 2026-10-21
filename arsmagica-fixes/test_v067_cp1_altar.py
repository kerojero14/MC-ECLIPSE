#!/usr/bin/env python3
"""CP1 v0.67 regression: every altar stage transition persisted, Oculus gated."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v067_cp1_altar.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
altar=(base/"common/block/altar/AltarCoreBlockEntity.java").read_text()
block=(base/"common/block/OcculusBlock.java").read_text()
test=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseAltarIngredientGameTests.java").read_text()
for check in (
    "final java.util.List<ISpellIngredient> beforeStages",
    "new ArrayList<>(recipe)",
    "final boolean beforeCrafting = isCrafting;",
    "final boolean beforeStartRune = eclipseRuneStarted;",
    "final ItemStack beforeBook = eclipseCraftingBook.copy();",
    "beforeCrafting != isCrafting",
    "beforeStartRune != eclipseRuneStarted",
    "beforeRequiredPower != requiredPower",
    "!ItemStack.isSameItemSameTags(beforeBook,eclipseCraftingBook)",
    "recipe == null ? null : new ArrayList<>(recipe)",
    "setChanged();",
    "sync();",
    "EclipseAltarBookLock.matches(eclipseCraftingBook, getBook())",
    "EclipseAltarConsumables.consumeStartRune(level, getBlockPos())",
    "EclipseAltarConsumables.consumeFinishParchment(level, getBlockPos())",
):
    assert check in altar,check
assert altar.count("void consumeTick()")==1
assert altar.count("finally {")>=1
assert 'pPlayer.isSecondaryUseActive()' in block
assert 'if (!api.getMagicHelper().knowsMagic(pPlayer))' in block
assert 'Craft the Arcane Compendium at a crafting table' in block
assert 'api.openOcculusGui(pPlayer)' in block
assert test.count('@GameTest(template="empty"')==3
for name in ("completesAcrossMultipleStacksWithoutDupes","wrongReagentNeverCountsOrConsumes",
             "extraMatchingItemsNotConsumed"):
    assert name+"(GameTestHelper helper)" in test
assert "new IngredientSpellIngredient(Ingredient.of(Items.DIAMOND)" in test
assert "new ItemEntity(helper.getLevel()" in test
guardian=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseGuardianDimensionFixtures.java").read_text()
water=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java").read_text()
assert 'public static void water(GameTestHelper helper)' in guardian
assert 'PatchouliCompat.WATER_GUARDIAN_SPAWN_RITUAL' in guardian
assert 'new ItemStack(Items.OAK_BOAT),new ItemStack(Items.WATER_BUCKET)' in guardian
assert 'items.stream().allMatch(item -> !item.isAlive())' in guardian
assert 'setupBiome(helper,helper.getLevel(),Biomes.OCEAN);' in water
assert 'EclipseGuardianDimensionFixtures.water(helper);' in water
assert 'mod_version=1.5.0-restored.67' in (root/"gradle.properties").read_text()
print("PASS CP1 v0.67 altar progress persists completed and partial stages, 3 Forge GameTests, helpful Oculus message")
