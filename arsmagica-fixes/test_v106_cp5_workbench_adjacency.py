#!/usr/bin/env python3
"""CP5 v1.06 actual adjacent-inventory source acceptance (NO Forge run).

Test that source has player-confirmed upgrade-authorized server transfer,
never force-loads chunks, preflights destination, handles extraction state
drift without deleting or duplicating items, and exposes real UI click.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: test_v106_cp5_workbench_adjacency.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
be=(base/"common/block/workbench/EclipseMagiciansWorkbenchBlockEntity.java").read_text()
menu=(base/"common/block/workbench/EclipseMagiciansWorkbenchMenu.java").read_text()
screen=(base/"client/gui/EclipseMagiciansWorkbenchScreen.java").read_text()
for pattern in (
    "public boolean importAdjacentItem(Player player)",
    "!stillValid(player) ||!getUpgradeStatus(UPG_ADJ_INV)",
    "for(net.minecraft.core.Direction side:net.minecraft.core.Direction.values())",
    "if(!level.hasChunkAt(neighborPos))continue;",
    "neighbor.getCapability(",
    "ForgeCapabilities.ITEM_HANDLER,side.getOpposite()",
    "Math.min(source.getSlots(),54)",
    "ItemStack preview=source.extractItem(index,1,true);",
    "if(!insertIntoStorage(simulated,preview))continue;",
    "ItemStack extracted=source.extractItem(index,1,false);",
    "if(!insertIntoStorage(committed,extracted))",
    "source.insertItem(index,extracted,false)",
    "Containers.dropItemStack(",
    "contents=committed;",
    "setChanged();",
    "return true;",
):
    assert pattern in be,pattern
assert be.index("source.extractItem(index,1,true)") < be.index(
    "if(!insertIntoStorage(simulated,preview))continue;") < be.index(
    "source.extractItem(index,1,false)") < be.index("contents=committed;")
assert "level.getChunk(" not in be
assert "if(id==2)return be.importAdjacentItem(player);" in menu
assert "if(id==2)" in menu and "be.craft(player,id)" in menu
assert 'Component.literal("Pull item")' in screen
assert "handleInventoryButtonClick(menu.containerId,2)" in screen
assert "mod_version=1.5.0-restored.106" in (root/"gradle.properties").read_text()
suite=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP5AdjacentWorkbenchGameTests.java").read_text()
assert suite.count('@GameTest(template="empty"')==5
for method in (
    "noUpgradeForbidsPull",
    "oneUpgradePullMovesOneNotFive",
    "fullTargetStorageNeverExtracts",
    "pulledItemsCanBeActuallyCrafted",
    "storedAdjacentUpgradeAndImportedItemsRoundtripNBT",
):
    assert method in suite,method
print("PASS CP5 v1.06: player-triggered 1-item adjacent Forge transfer, preflight and fallback, real menu/UI, 5 pending in-world Forge tests")
