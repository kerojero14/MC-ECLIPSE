#!/usr/bin/env python3
"""CP6 v1.23 source gate incl. visible original art and real GUI.
This is a STATIC check; it never claims Java/Forge runtime acceptance.
"""
from pathlib import Path
import sys,json,hashlib
if len(sys.argv)!=2:raise SystemExit("Usage: test_v123_cp6_flicker_gui_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1]);java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
asset=root/"src/main/resources/assets/arsmagicalegacy"
def js(path):return (java/path).read_text(encoding="utf-8")
menu=js("common/block/flicker/EclipseFlickerHabitatMenu.java")
be=js("common/block/flicker/FlickerHabitatBlockEntity.java")
block=js("common/block/flicker/FlickerBlock.java")
screen=js("client/gui/EclipseFlickerHabitatScreen.java")
client=js("client/ClientInit.java")
renderer=js("client/renderer/entity/EclipseFlickerRenderer.java")
register=js("common/init/AMMenuTypes.java")
model=json.loads((asset/"models/item/flicker_jar.json").read_text(encoding="utf-8"))
filled=json.loads((asset/"models/item/flicker_jar_filled.json").read_text(encoding="utf-8"))
game=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
files=[
"EclipseCP6OriginalFlickerGameTests.java",
"EclipseCP6BaseHabitatGameTests.java",
"EclipseCP6HabitatSlotGameTests.java",
"EclipseCP6RealFlickersGameTests.java",
"EclipseCP6FlickerIntegrationGameTests.java",
"EclipseCP6HabitatMenuGameTests.java"
]
checks={
 "one_gui_flicker_slot":'SlotItemHandler(inventory,0,79,47)' in menu and
     'slots.get(0).mayPlace(stack)' in menu,
 "gui_player_inventory":'new Slot(player,9+y*9+x' in menu and
     'new Slot(player,x,8+x*18,142)' in menu,
 "menu_has_server_validity":'owner.getLevel().getBlockEntity(at)==owner' in menu and
     'player.distanceToSqr(' in menu,
 "menu_provided_by_habitat":'implements net.minecraft.world.MenuProvider' in be
     and 'new EclipseFlickerHabitatMenu(id,inventory,this)' in be,
 "menu_registered":'ECLIPSE_FLICKER_HABITAT = AMRegistries.MENU_TYPES.register' in register,
 "network_open_screen":'NetworkHooks.openScreen(server,habitat,' in block,
 "screen_registered":'EclipseFlickerHabitatScreen::new' in client,
 "actual_background":'textures/gui/flicker_habitat.png' in screen and
     (asset/"textures/gui/flicker_habitat.png").is_file(),
 "original_flicker_art_sha256":hashlib.sha256((asset/"textures/entity/flicker.png").read_bytes()).hexdigest()
     =="c832b2ce5ecb2b1c66b141bbc791c71da77663fb6f37ff31c219ac00a601596b",
 "original_jar_bottle_and_flicker_frames":all((asset/name).is_file() for name in
     ["textures/item/flickerjar_bottle_frame0.png","textures/item/flickerjar_flicker_frame0.png"]),
 "filled_model_override":model.get("overrides",[{}])[0].get("predicate",{}).get("arsmagicalegacy:filled")==1.0
     and len(filled.get("textures",{}))==2,
 "affinity_color_by_jar":"AMItems.ECLIPSE_FLICKER_JAR.get()" in client and
     'case "lightning"->' in client and 'isEmptyJar(stack)?0.0F:1.0F' in client,
 "renderer_uses_original_texture":'new ResourceLocation("arsmagicalegacy","textures/entity/flicker.png")' in renderer,
 "game_tests_count_28":sum((game/n).read_text(encoding="utf-8").count("@GameTest(") for n in files)==28,
 "source_version_v123":"mod_version=1.5.0-restored.123" in
     (root/"gradle.properties").read_text(encoding="utf-8")
}
bad=[name for name,result in checks.items() if not result]
if bad:raise RuntimeError("CP6 v1.23 source check failed: "+repr(bad))
(root/"cp6_v123_source_evidence.json").write_text(json.dumps({
 "checks":checks,"source_gates_passed":len(checks),"forge_compiled":False,
 "forge_gametests_defined":28,"forge_gametests_executed":0,
 "dedicated_server_tested":False,"survival_tested":False,
 "final_cp6_acceptance":False,
 "original_gui_art_included":True,
 "original_sprite_frame0_only":True
},indent=2)+"\n",encoding="utf-8")
print("PASS CP6 v1.23: 15 source/asset checks; 28 Forge GameTests defined, 0 executed")
