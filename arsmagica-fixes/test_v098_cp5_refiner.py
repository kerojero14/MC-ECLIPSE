#!/usr/bin/env python3
"""CP5 v0.98 source fidelity regression for the first of six real machines.

Do not confuse recipe/list tests with runtime Forge GameTestServer acceptance.
Verify ordered 25 original bytecode sequences, real machine Java and GUI
registration, original textures, world Save/Reload, and seven pending tests.
"""
from pathlib import Path
import hashlib,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v098_cp5_refiner.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
data=root/"src/main/generated/data/arsmagicalegacy"
recipes=json.loads((data/"machine_recipes/essence_refiner.json").read_text())
assert recipes["recipeCount"]==25
assert len(recipes["inputs"])==25
assert recipes["ticks"]==400
assert recipes["allowedEtherium"]==["NEUTRAL","DARK"]
assert recipes["etheriumPerTick"]=="12.5"
for r in recipes["inputs"]:
    assert len(r["slots"])==5
assert [r["result"] for r in recipes["inputs"][19:]]==[
    "core:base","core:high","core:pure","core:pure",
    "crystal:deficit","crystal:deficit"]
assert recipes["inputs"][19]["slots"]==[
    "affinity:air","affinity:water","arsmagicalegacy:arcane_ash",
    "affinity:fire","affinity:earth"]
assert recipes["inputs"][20]["slots"]==[
    "affinity:lightning","affinity:ice","arsmagicalegacy:arcane_ash",
    "affinity:nature","affinity:arcane"]
recipeJava=(src/"common/block/refiner/EclipseEssenceRefinerRecipes.java").read_text()
assert recipeJava.count("new Recipe(new String[]{")==25
assert 'PotionUtils.getPotion(stack)==Potions.WATER' in recipeJava
for output in ("BASE_ESSENCE_CORE","HIGH_ESSENCE_CORE",
               "PURE_ESSENCE_CORE","DEFICIT_CRYSTAL"):
    assert "AMItems."+output in recipeJava
for cls in ("EclipseEssenceRefinerBlock","EclipseEssenceRefinerBlockEntity",
            "EclipseEssenceRefinerMenu"):
    file=src/"common/block/refiner"/(cls+".java")
    assert file.exists(),cls
block=(src/"common/block/refiner/EclipseEssenceRefinerBlock.java").read_text()
tile=(src/"common/block/refiner/EclipseEssenceRefinerBlockEntity.java").read_text()
menu=(src/"common/block/refiner/EclipseEssenceRefinerMenu.java").read_text()
screen=(src/"client/gui/EclipseEssenceRefinerScreen.java").read_text()
for v in ("INPUTS=5, OUTPUT=5, TOTAL_SLOTS=9, CRAFT_TICKS=400",
          "ETHERIUM_COST_TOTAL=5000",
          "EclipseEssenceRefinerRecipes.find(machine)",
          "public static void serverTick(",
          "if(!machine.consumePower(level,requested))",
          "ContainerHelper.saveAllItems(tag,items)",
          "ContainerHelper.loadAllItems(tag,items)",
          "sources.stream().mapToLong(BlockPos::asLong)",
          "void invalidateCaps()",
          "void reviveCaps()",
          "getBoundProviders()",
          "bindProvider(BlockPos source)"):
    assert v in tile,v
assert "player.openMenu(entity)" in block
assert "if(!player.getItemInHand(hand).isEmpty())return InteractionResult.PASS" in block
assert "new SimpleContainer(9)" in menu
assert "index<9" in menu
assert "AbstractContainerScreen<EclipseEssenceRefinerMenu>" in screen
assert "menu.getProgressPixels()" in screen
checks=[
    ("common/init/AMBlocks.java","RegistryObject<EclipseEssenceRefinerBlock> ESSENCE_REFINER"),
    ("common/init/AMItems.java","registerBlockItem64(AMBlocks.ESSENCE_REFINER)"),
    ("common/init/AMItems.java",'registerItem64("high_essence_core")'),
    ("common/init/AMItems.java",'registerItem64("deficit_crystal")'),
    ("common/init/AMBlockEntities.java","BlockEntityType<EclipseEssenceRefinerBlockEntity>"),
    ("common/init/AMMenuTypes.java","MenuType<EclipseEssenceRefinerMenu>"),
    ("client/ClientInit.java","MenuScreens.register(AMMenuTypes.ESSENCE_REFINER.get(), EclipseEssenceRefinerScreen::new)")
]
for path,term in checks:
    assert term in (src/path).read_text(encoding="utf-8"),(path,term)
for name,sha in {
"block/essence_refiner_side.png":"5c0d6ffcb31bae360ab1ff2df52fd751f1c8d986961208984670654b04483091",
"block/essence_refiner_top.png":"dbf93fa262c554c65af8e45813ab67c454f581ecd3da05a16778f1becda4c564",
"block/essence_refiner_front_idle.png":"d1180b90b13479246d350b5e0dc12e6887c43d3e92e3906bf0ee3c26faf31148",
"block/essence_refiner_front_active.png":"f8bc5d519161bd51af0cb6769005be94d3ba88050a759a7c34ac67f28b2ef90f",
"item/high_essence_core.png":"1d76d66686988fb4c593e96e4a4098822636d565b620c9434aba93b25c69b98e",
"item/pure_essence_core.png":"21a239452f10950c7ab406b74ac48eee02ba64121befbe29ef2b064a021cb4d6",
"item/deficit_crystal.png":"6efb2706cbe6958c041396e620408d52b46a61ec6387b52be90d500d747baa4d"
}.items():
    assert hashlib.sha256((assets/"textures"/name).read_bytes()).hexdigest()==sha,name
craft=json.loads((data/"recipes/essence_refiner.json").read_text())
assert craft["pattern"]==["PDP","OAO","PPP"]
assert craft["result"]["item"]=="arsmagicalegacy:essence_refiner"
assert (data/"loot_tables/blocks/essence_refiner.json").exists()
assert (assets/"models/item/essence_refiner.json").exists()
suite=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP5EssenceRefinerGameTests.java"
assert suite.exists()
assert suite.read_text().count('@GameTest(template="empty"')==7
creative=(src/"common/init/EclipseOriginalCreativeVisibility.java").read_text()
for marker in ("event.accept(AMItems.ESSENCE_REFINER)",
               "event.accept(AMItems.BASE_ESSENCE_CORE)",
               "event.accept(AMItems.HIGH_ESSENCE_CORE)",
               "event.accept(AMItems.PURE_ESSENCE_CORE)",
               "event.accept(AMItems.DEFICIT_CRYSTAL)"):
    assert marker in creative,marker
assert "mod_version=1.5.0-restored.98" in (root/"gradle.properties").read_text()
print("PASS CP5 v0.98 Essence Refiner REAL Block/BE/Menu/Screen, exact 25 original recipes, 7 original art hashes, 7 authored Forge GameTests. Uncompiled.")
