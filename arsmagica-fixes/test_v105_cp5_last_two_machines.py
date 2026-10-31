#!/usr/bin/env python3
"""CP5 v1.05 six-machine SOURCE installation and historical-layout audit.

Check actual classes, registration, real GUI, recipes, original PNG SHA256,
PowerNode guards and ten newly authored Forge GameTests. This gate does NOT
compile Forge Java nor run GameTestServer; final JAR remains deferred.
"""
import hashlib,json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v105_cp5_last_two_machines.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated/data/arsmagicalegacy"
machines={
"essence_refiner":("refiner","EclipseEssenceRefiner"),
"calefactor":("calefactor","EclipseCalefactor"),
"armor_imbuer":("imbuer","EclipseArmorImbuer"),
"arcane_reconstructor":("reconstructor","EclipseArcaneReconstructor"),
"arcane_deconstructor":("deconstructor","EclipseArcaneDeconstructor"),
"magicians_workbench":("workbench","EclipseMagiciansWorkbench"),
}
for name,(folder,classname) in machines.items():
    for suffix in ("Block","BlockEntity","Menu"):
        assert (java/"common/block"/folder/(classname+suffix+".java")).is_file(),name+suffix
    assert (java/"client/gui"/(classname+"Screen.java")).is_file(),name+" GUI"
    reg=java/"common/init"
    for p,fragment in (
        ("AMBlocks.java",f'BLOCKS.register("{name}"'),
        ("AMItems.java","registerBlockItem64(AMBlocks."+name.upper()+")"),
        ("AMBlockEntities.java",f'BLOCK_ENTITY_TYPES.register("{name}"'),
        ("AMMenuTypes.java",f'MENU_TYPES.register("{name}"'),
    ):
        assert fragment in (reg/p).read_text(encoding="utf-8"),(name,p)
    assert ("MenuScreens.register(AMMenuTypes."+name.upper()+".get()") in (
        java/"client/ClientInit.java").read_text(encoding="utf-8"),name
    assert (assets/"models/item"/(name+".json")).exists(),name
    assert (assets/"blockstates"/(name+".json")).exists(),name
    assert (generated/"recipes"/(name+".json")).exists(),name
    assert (generated/"loot_tables/blocks"/(name+".json")).exists(),name
    assert "event.accept(AMItems."+name.upper()+");" in (
        reg/"EclipseOriginalCreativeVisibility.java").read_text(encoding="utf-8"),name

dec=(java/"common/block/deconstructor/EclipseArcaneDeconstructorBlockEntity.java").read_text()
for needle in (
    "TOTAL_SLOTS=16, CRAFT_TICKS=200;",
    "DECONSTRUCTION_POWER_MILLI=1250;",
    "EtheriumType.DARK",
    "getDeconstructionIngredients(Level level,ItemStack input)",
    "RecipeType.CRAFTING",
    "getResultItem(level.registryAccess())",
    "output.getCount()!=1",
    "outputsFit(again)",
    "commitOutputs(again)",
    "powerRemainderMilli=Math.floorMod(tag.getInt(FRACTION),1000)",
    "consumePower(level,due)",
    "EclipsePowerNodePathfinder.connected(level,source,worldPosition)",
):
    assert needle in dec,needle
assert dec.index("consumePower(level,due)")<dec.index("commitOutputs(again)")
menu=(java/"common/block/deconstructor/EclipseArcaneDeconstructorMenu.java").read_text()
assert "checkContainerSize(machine,16)" in menu
assert "new Slot(machine,0,8,35)" in menu
assert "k+1,8+k*18,84" in menu
assert "k+10,62+k*18,28" in menu
assert "k+13,116+k*18,49" in menu

wb=(java/"common/block/workbench/EclipseMagiciansWorkbenchBlockEntity.java").read_text()
for needle in (
    "TOTAL_SLOTS=48, STORAGE_START=18, STORAGE_SLOTS=27",
    "RUNES_START=45",
    "UPG_CRAFT=1,UPG_ADJ_INV=2",
    "getRememberedOutputs()",
    "toggleRecipeLocked(int index)",
    "CraftingContainer matrix=new TransientCraftingContainer(owner,size,size)",
    "RecipeType.CRAFTING",
    "recipe.getRemainingItems(matrix)",
    "if(!insertIntoStorage(future,result))return false;",
    "contents=future;",
    "ContainerHelper.saveAllItems(tag,contents)",
    "ContainerHelper.loadAllItems(tag,contents)",
    "new RangedWrapper(new InvWrapper(this),STORAGE_START,STORAGE_START+STORAGE_SLOTS)",
):
    assert needle in wb,needle
assert "import net.minecraft.world.inventory.TransientCraftingContainer;" in wb, "Workbench transient crafting container import"
wbmenu=(java/"common/block/workbench/EclipseMagiciansWorkbenchMenu.java").read_text()
assert "checkContainerSize(bench,48)" in wbmenu
assert "be.craft(player,id)" in wbmenu
assert "i+45,218,26+i*18" in wbmenu
for item in ("WORKBENCH_CRAFT_UPGRADE","WORKBENCH_STORAGE_UPGRADE"):
    for p in ("AMItems.java","EclipseOriginalCreativeVisibility.java"):
        assert item in (java/"common/init"/p).read_text(encoding="utf-8"),item
    assert (assets/"models/item"/(item.lower()+".json")).exists(),item

dec_recipe=json.loads((generated/"recipes/arcane_deconstructor.json").read_text())
assert dec_recipe["pattern"]==["IGR","WDW","WWW"]
assert dec_recipe["key"]["I"]["item"]=="arsmagicalegacy:standard_focus"
assert dec_recipe["key"]["R"]["item"]=="arsmagicalegacy:pure_essence_core"
assert dec_recipe["key"]["W"]["item"]=="arsmagicalegacy:witchwood_planks"
assert dec_recipe["key"]["D"]["item"]=="arsmagicalegacy:deficit_crystal"
assert dec_recipe["key"]["G"]["item"]=="minecraft:glass"
wb_recipe=json.loads((generated/"recipes/magicians_workbench.json").read_text())
assert wb_recipe["pattern"]==["COC","SWS","LHL"]
assert wb_recipe["key"]["O"]["item"]=="minecraft:white_carpet"
assert wb_recipe["key"]["S"]["tag"]=="minecraft:wooden_slabs"
assert wb_recipe["key"]["W"]["tag"]=="minecraft:logs"
craft_upgrade=json.loads((generated/"recipes/workbench_craft_upgrade.json").read_text())
assert craft_upgrade["type"]=="minecraft:crafting_shapeless"
assert len(craft_upgrade["ingredients"])==5
assert (generated/"recipes/workbench_storage_upgrade.json").exists()
expectedPNG={
"block/arcane_deconstructor_top.png":"f0c52375fdd417866488957142e9dcff9398f77913576c43a7da9585be4c7c93",
"block/arcane_deconstructor_front_idle.png":"a509e70bb4d3e1e64ca0d15a019d9aea3ccc8623918f26c06610458b2bdf5840",
"block/arcane_deconstructor_side.png":"ee5fcbe2d7b0f2dc57373a7741b623e62c5a2079ed1d63fc876d39e0a22e69f0",
"block/arcane_deconstructor_bottom.png":"193389b6466b8028e51e9e94f3e75f3984aa66c8c850fd01da1c9a57bfbf2fa4",
"block/magicians_workbench_atlas.png":"fcbecdfc129ae952ad11b6b7976d3e891ff00fd3f3b6c623fe3b98d15a961903",
"block/magicians_workbench_preview.png":"e7724d2d365b6f6b72f14aa5eddd774170fd5dcb9f08aee4afdf7031d8a53561",
"item/workbench_upgrade.png":"7cd2bba6557e966a4056641e58e1841548df7d8c4e70abecb6301b6607702fa8",
}
for name,sha in expectedPNG.items():
    resource=assets/"textures"/name
    assert hashlib.sha256(resource.read_bytes()).hexdigest()==sha,name
newSuites={
"EclipseCP5DeconstructorGameTests":5,
"EclipseCP5WorkbenchGameTests":5,
}
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
for name,num in newSuites.items():
    source=(tests/(name+".java")).read_text()
    assert source.count('@GameTest(template="empty"')==num,name
assert "mod_version=1.5.0-restored.105" in (root/"gradle.properties").read_text()
report={
 "checkpoint":"CP5","sourceVersion":"1.5.0-restored.105",
 "sourceMachineRegistrations":list(machines),
 "machinePortsWritten":6,"originalMachineCount":6,
 "cp5ForgeTestsAuthored":32,
 "newForgeTestsInThisBatch":10,
 "historicalRecipeDisassembly":"only authentic one-result vanilla/Forge crafting recipes; spell NBT refund still open",
 "recipeIngredientsValidatedAgainstOriginalJAR":True,
 "historicalWorkbench":"two crafting grids/storage/memory; adjacent inventory sourcing and 3D drawers still open",
 "compiledWithForge":False,"forgeGameTestsExecuted":False,
 "survivalMultiplayerAccepted":False,"jarBuilt":False,
 "status":"SIX SOURCE PORTS; CP5 FULL ORIGINAL/RUNTIME PARITY NOT VERIFIED"
}
(root/"cp5_v105_source_coverage.json").write_text(json.dumps(report,indent=2)+"\n")
print("PASS CP5 v1.05 six source machine registrations, real last two Java machines, 10 new tests, original graphics; Forge runtime acceptance NOT executed")
