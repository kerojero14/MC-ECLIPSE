#!/usr/bin/env python3
"""CP5 v1.07 final SOURCE-ONLY fidelity check after both new Workbench features.

The 41 Forge GameTests remain unexecuted. This gate does not build the JAR.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: test_v107_cp5_workbench_fidelity.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
bench=(src/"common/block/workbench/EclipseMagiciansWorkbenchBlockEntity.java").read_text()
menu=(src/"common/block/workbench/EclipseMagiciansWorkbenchMenu.java").read_text()
screen=(src/"client/gui/EclipseMagiciansWorkbenchScreen.java").read_text()
mandatory={
 "actual neighboring storage import":"public boolean importAdjacentItem(Player player)",
 "upgrade guard":"!getUpgradeStatus(UPG_ADJ_INV)",
 "only loaded side neighbors":"if(!level.hasChunkAt(neighborPos))continue;",
 "bounded virtual inventory":"Math.min(source.getSlots(),54)",
 "extract simulation":"source.extractItem(index,1,true)",
 "destination preflight":"if(!insertIntoStorage(simulated,preview))continue;",
 "real source withdrawal":"source.extractItem(index,1,false)",
 "rollback original inventories":"source.insertItem(index,extracted,false)",
 "last-resort no-loss drop":"net.minecraft.world.Containers.dropItemStack(",
 "true transaction destination":"contents=committed;",
 "stored recipe readable":"public boolean isRecipeLocked(int index)",
 "stored recipe toggles":"public void toggleRecipeLocked(int index)",
 "reuse preserves history lock":"tag.putBoolean(\"locked\",wasLocked);",
 "memory item preserved":"rememberedRecipes.add(0,tag);",
 "memory NBT save":"tag.put(MEMORIES,saved);",
 "memory NBT reload":"rememberedRecipes.add(entry.copy());",
 "all memory slots private":"STORAGE_START=18, STORAGE_SLOTS=27",
}
for label,needle in mandatory.items():assert needle in bench,(label,needle)
assert bench.index("source.extractItem(index,1,true)")<bench.index(
    "if(!insertIntoStorage(simulated,preview))continue;")<bench.index(
    "source.extractItem(index,1,false)")<bench.index("contents=committed;")
assert "if(id==2)return be.importAdjacentItem(player);" in menu
assert "if(id==3)" in menu
assert "be.toggleRecipeLocked(0);" in menu
assert "be.craft(player,id)" in menu
assert "handleInventoryButtonClick(menu.containerId,2)" in screen
assert "handleInventoryButtonClick(menu.containerId,3)" in screen
assert 'Component.literal("Pull item")' in screen
assert 'Component.literal("Lock last")' in screen
suite_counts={
"EclipseCP5EssenceRefinerGameTests":7,
"EclipseCP5CalefactorGameTests":5,
"EclipseCP5ReconstructorGameTests":5,
"EclipseCP5ImbuerGameTests":5,
"EclipseCP5DeconstructorGameTests":5,
"EclipseCP5WorkbenchGameTests":5,
"EclipseCP5AdjacentWorkbenchGameTests":5,
"EclipseCP5WorkbenchMemoryGameTests":4,
}
assert sum(suite_counts.values())==41
testfolder=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
for name,num in suite_counts.items():
    text=(testfolder/(name+".java")).read_text()
    assert text.count('@GameTest(template="empty"')==num,(name,num)
assert "mod_version=1.5.0-restored.107" in (root/"gradle.properties").read_text()
report={
 "checkpoint":"CP5",
 "version":"1.5.0-restored.107",
 "machineSourcePorts":6,
 "realAdjacentInventoryUpgrade":{
    "implemented":True,
    "mode":"user-requested one item at a time",
    "requiresUpgrade":True,
    "boundedSourceSlots":54,
    "onlyLoadedNeighbors":True,
    "preflightAndRollback":True,
 },
 "recipeMemoryLock":{
    "implemented":True,
    "trigger":"server-side menu button",
    "persistsAcrossRepeatedCrafts":True,
    "NBT":True,
 },
 "forgeCP5GameTestsAuthored":sum(suite_counts.values()),
 "forgeCP5GameTestsExecuted":False,
 "javaCompiled":False,
 "survivalAndMultiplayerAccepted":False,
 "jarBuilt":False,
 "historicalRemaining":["spell-item deconstruction parity",
    "keystone/rune security","original 3D drawers, multiblocks and GUIs",
    "all Armor Imbuements and Calefactor special recipes",
    "runtime acceptance"],
}
(root/"cp5_v107_source_evidence.json").write_text(
    json.dumps(report,indent=2)+"\n",encoding="utf-8")
print("PASS CP5 v1.07: actual neighbor inventory and recipe lock installed, 41 real Forge GameTests written, no runtime success claim")
