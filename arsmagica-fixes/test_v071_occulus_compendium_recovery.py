#!/usr/bin/env python3
"""v0.71 static regression checks (not a replacement for Forge/in-game tests)."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v071_occulus_compendium_recovery.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def read(path):return (src/path).read_text(encoding="utf-8")
magic=read("common/magic/MagicHelper.java")
event=read("common/handler/EventHandler.java")
tick=read("common/handler/TickHandler.java")
occulus=read("common/block/OcculusBlock.java")
inscription=read("common/block/inscriptiontable/InscriptionTableBlock.java")
assert "public static boolean isArcaneCompendium(ItemStack candidate)" in magic
assert "ItemStack.isSameItem(canonical,candidate)" in magic
assert "expected.getAllKeys()" in magic and "Objects.equals(expected.get(key),actual.get(key))" in magic
assert "if (canonical.isEmpty() || candidate.isEmpty()" in magic
assert "getInventory().getContainerSize()" in magic
assert "if (player.level().isClientSide()) return false;" in magic
assert "helper.awardXp(player,0);" in magic
assert "helper.knowsMagic(player)" in magic
assert "if (event.getEntity().level().isClientSide()) return;" in event
assert "MagicHelper.isArcaneCompendium(event.getCrafting())" in event
assert "helper.awardXp(event.getEntity(), 0)" in event
assert "player.tickCount % 20 == 0" in tick and "MagicHelper.unlockFromCompendium(player)" in tick
assert "if (pLevel.isClientSide()) return InteractionResult.SUCCESS;" in occulus
assert "MagicHelper.unlockFromCompendium(pPlayer)" in occulus
assert "api.openOcculusGui(pPlayer);" in occulus
assert "MagicHelper.unlockFromCompendium(pPlayer)" in inscription
assert "mod_version=1.5.0-restored.71" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS v0.71 CP1 source checks: valid Compendium -> first level, server opens GUI, client waits for packet")
