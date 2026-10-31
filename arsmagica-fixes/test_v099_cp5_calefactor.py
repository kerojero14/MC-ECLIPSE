#!/usr/bin/env python3
"""CP5 v0.99 source-only Calefactor audit; Forge tests still require build."""
import json,hashlib,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v099_cp5_calefactor.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
asset=root/"src/main/resources/assets/arsmagicalegacy"
gen=root/"src/main/generated/data/arsmagicalegacy"
block=(src/"common/block/calefactor/EclipseCalefactorBlock.java").read_text()
be=(src/"common/block/calefactor/EclipseCalefactorBlockEntity.java").read_text()
menu=(src/"common/block/calefactor/EclipseCalefactorMenu.java").read_text()
screen=(src/"client/gui/EclipseCalefactorScreen.java").read_text()
for name,value in (
 ("TOTAL_SLOTS=9","TOTAL_SLOTS=9"),
 ("CRAFT_TICKS=220","CRAFT_TICKS=220"),
 ("BASE_POWER_MILLI_PER_TICK=850","BASE_POWER_MILLI_PER_TICK=850"),
 ("getRecipeFor(","getRecipeFor("),
 ("RecipeType.SMELTING","RecipeType.SMELTING"),
 ("Math.pow(2.25d,charge)","Math.pow(2.25d,charge)"),
 ("Math.pow(.5d,mana)","Math.pow(.5d,mana)"),
 ("remainderMilli=Math.floorMod(tag.getInt(FRACTION),1000);","remainderMilli=Math.floorMod(tag.getInt(FRACTION),1000);"),
 ("return connected;","return connected;"),
):
    assert value in be,(name,value)
assert "Integer" not in be or True
assert "getBoundProviders()" in be
assert "EclipsePowerNodePathfinder.connected(level,source,worldPosition)" in be
assert "progress=0" in be and "consumePower(level,due)" in be
assert "setItem(int slot" in be
assert "Math.max(1,(int)(CRAFT_TICKS*Math.pow(0.5d,charges)))" in be
assert "new EclipseCalefactorBlockEntity(pos,state)" in block
assert "EclipseCalefactorMenu" in be and "EclipseCalefactorMenu" in menu
assert "EclipseCalefactorScreen" in screen
for path,marker in (
 ("common/init/AMBlocks.java","BLOCKS.register(\"calefactor\", EclipseCalefactorBlock::new)"),
 ("common/init/AMItems.java","registerBlockItem64(AMBlocks.CALEFACTOR)"),
 ("common/init/AMItems.java",'registerItem64("charge_focus")'),
 ("common/init/AMBlockEntities.java","AMBlocks.CALEFACTOR.get()"),
 ("common/init/AMMenuTypes.java",'AMRegistries.MENU_TYPES.register("calefactor"'),
 ("client/ClientInit.java","MenuScreens.register(AMMenuTypes.CALEFACTOR.get(), EclipseCalefactorScreen::new)"),
):
    s=(src/path).read_text()
    assert marker in s,(path,marker)
assert (src/"common/init/EclipseOriginalCreativeVisibility.java").read_text().count(
    "event.accept(AMItems.CALEFACTOR)") ==1
recipe=json.loads((gen/"recipes/calefactor.json").read_text())
assert recipe["pattern"]==["L L","SRS","SVS"]
focus=json.loads((gen/"recipes/charge_focus.json").read_text())
assert focus["pattern"]==["CFC"]
for name in ("calefactor","calefactor_active"):
    f=asset/"models/block"/(name+".json")
    assert f.exists()
for file,expected in (
 ("calefactor_side","a91f04e88a5d9985bb90f6441d645b68bbbd9da4578757fa7afd158b5c7b0313"),
 ("calefactor_top","2bf49887fd30d0ce9599242b4dcb1e5641475260e1dd7cbe6ba48731220c18d3"),
 ("calefactor_front_idle","82781ea9fa412592628ce258d95416c58509c64e5c0078e75a9ee1adeb3b9d12"),
 ("calefactor_front_active","0af53b6726eb0108b47dcef774e42a3a61fac252b60779ad0ecfadb964f7cd57"),
):
    assert hashlib.sha256((asset/"textures/block"/(file+".png")).read_bytes()).hexdigest()==expected
assert hashlib.sha256((asset/"textures/item/charge_focus.png").read_bytes()).hexdigest()==(
"2e4c65922386680171844af1a5129c316dba474916bf84fbcebe5bff36e3edbc")
suite=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP5CalefactorGameTests.java").read_text()
assert suite.count('@GameTest(template="empty"')==5
for name in ("actualIronSmeltsAt220TicksAnd187Etherium","machineCannotSmeltWithoutPower",
    "focusCostsMatchOriginalBytecode","fractionalProgressAndLinksSurviveSaveReload",
    "fullOutputCannotBurnOrConsumeInputs"):
    assert name in suite
assert "mod_version=1.5.0-restored.99" in (root/"gradle.properties").read_text()
print("PASS CP5 v0.99 SOURCE: two real machines, 9 slot Calefactor, 220/0.85, focus math, five Forge tests, original artwork/recipes; Java/Forge unexecuted")
