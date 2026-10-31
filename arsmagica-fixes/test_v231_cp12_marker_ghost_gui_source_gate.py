#!/usr/bin/env python3
"""CP12 v2.31 source-only validator for original 3x3 Ghost Filter GUI.
This is NOT a substitute for an actual Forge GameTestServer.
"""
from pathlib import Path
import json,sys,struct
if len(sys.argv)!=2:raise SystemExit("Usage: test_v231_cp12_marker_ghost_gui_source_gate.py upstream")
root=Path(sys.argv[1]);java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
def source(p):return (java/p).read_text(encoding="utf-8")
menu=source("common/block/crystal/EclipseCrystalMarkerMenu.java")
block=source("common/block/crystal/EclipseCrystalMarkerBlock.java")
be=source("common/block/crystal/EclipseCrystalMarkerBlockEntity.java")
gui=source("client/gui/EclipseCrystalMarkerScreen.java")
names={
 "EclipseCP12TransportGameTests.java":8,
 "EclipseCP12NegativeGameTests.java":3,
 "EclipseCP12EverstoneGameTests.java":5,
 "EclipseCP12CrystalMarkerGameTests.java":4,
 "EclipseCP12MarkerTransportGameTests.java":5,
 "EclipseCP12MarkerBatchGameTests.java":3,
 "EclipseCP12MarkerGhostMenuGameTests.java":4}
count={k:(test/k).read_text(encoding="utf-8").count("@GameTest(") for k in names}
png=(root/"src/main/resources/assets/arsmagicalegacy/textures/gui/crystal_marker.png").read_bytes()
checks={
 "original_256_gui_atlas":png[:8]==bytes((137,80,78,71,13,10,26,10))
                           and struct.unpack(">II",png[16:24])==(256,256)
                           and len(png)>=33
                           and png[12:16]==b"IHDR"
                           and png[-12:-8]==bytes((0,0,0,0))
                           and png[-8:-4]==b"IEND",
 "original_3x3_ghost_slots":all(t in menu for t in (
    "slot=row*3+col","62+col*18,19+row*18","new SlotItemHandler(")),
 "36_player_slots":"new Slot(inv,9+row*9+col,8+col*18,84+row*18)" in menu
                   and "new Slot(inv,col,8+col*18,142)" in menu,
 "no_ghost_item_extraction":all(t in menu for t in (
    "mayPickup(Player player){return false;}",
    "mayPlace(ItemStack stack){return false;}","return ItemStack.EMPTY;")),
 "ghost_click_handled_on_server_only":
    all(t in menu for t in ("if(player.level().isClientSide()",
           "marker.setGhostFilter(slotId,sample)",
           "marker.setGhostFilter(slotId,ItemStack.EMPTY)",
           "broadcastChanges();")),
 "physical_carried_stack_never_shrunk":"getCarried()" in menu and
    "shrink(" not in menu and "getInventory().add(" not in menu,
 "block_no_real_item_consumption":"held.shrink(" not in block and
    "player.getInventory().add(removed)" not in block,
 "server_open_screen":'NetworkHooks.openScreen(server,be,' in block,
 "MenuProvider_registered":"implements net.minecraft.world.MenuProvider" in be
            and "ECLIPSE_CRYSTAL_MARKER" in source("common/init/AMMenuTypes.java"),
 "screen_registered":"MenuScreens.register(AMMenuTypes.ECLIPSE_CRYSTAL_MARKER.get()" in
                        source("client/ClientInit.java"),
 "all_32_CP12_GameTests_DEFINED":count==names and sum(count.values())==32,
 "version_231":"mod_version=1.5.0-restored.231" in
               (root/"gradle.properties").read_text()
}
report={"checkpoint":"CP12 PARTIAL v2.31","cp12_java_gametests_defined":32,
 "executed_gametests":0,"forge_build_verified":False,
 "original_ghost_gui":"9 ghost item samples, no physical item withdrawal",
 "remaining":["Spell Export dynamic altar sampling",
  "original Crystal Marker recipes/tier progression",
  "full Slipstream power graph, dimension transfer",
  "Forge compile/GameTestServer, actual 2-player survival and restart"],
 "checks":checks}
(root/"cp12_v231_source_evidence.json").write_text(
    json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("CP12 ghost GUI source gate FAILED: "+", ".join(bad))
print("CP12 v2.31 SOURCE gate passed IF executed. Forge build unconfirmed; 32 GameTests defined, none run.")
