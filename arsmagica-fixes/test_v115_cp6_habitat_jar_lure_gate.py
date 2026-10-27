#!/usr/bin/env python3
"""CP6 v1.13-v1.15 integrity gate over applied Forge Java, not a runtime test."""
from pathlib import Path
import hashlib, json, sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: test_v115_cp6_habitat_jar_lure_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
read=lambda file: (src/file).read_text(encoding="utf-8")
be=read("common/block/flicker/FlickerHabitatBlockEntity.java")
menu=read("common/block/flicker/EclipseFlickerHabitatMenu.java")
block=read("common/block/flicker/FlickerBlock.java")
lure=read("common/block/flicker/FlickerLureBlockEntity.java")
jar=read("common/item/EclipseFlickerJarItem.java")
entity=read("common/entity/EclipseFlickerEntity.java")
types=read("common/init/AMMenuTypes.java")
reg=read("common/init/AMEntities.java")
client=read("client/ClientInit.java")
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6HabitatJarLureGameTests.java").read_text(encoding="utf-8")
assets=root/"src/main/resources/assets/arsmagicalegacy/textures"
checks={
    "one_real_slot": "new net.minecraftforge.items.ItemStackHandler(1)" in be and "getContainerSize(){return 1;}" in be,
    "focus_or_jar_only": "FlickerFocusItem" in be and "EclipseFlickerJarItem" in be and "control.isItemValid(0,stack)" in be,
    "nbt_survival": 'tag.put("eclipse_flicker_control",control.serializeNBT())' in be
        and 'control.deserializeNBT(tag.getCompound("eclipse_flicker_control"))' in be,
    "server_capability_and_lifecycle": "ForgeCapabilities.ITEM_HANDLER" in be and "controlCap.invalidate()" in be
        and "reviveCaps()" in be,
    "server_authorized_gui": "NetworkHooks.openScreen(server,habitat,pos)" in block
        and "implements net.minecraft.world.Container, net.minecraft.world.MenuProvider" in be,
    "real_one_slot_menu": menu.count("addSlot(new Slot(habitat,0,79,47)") ==1
        and "getMaxStackSize(){return 1;}" in menu
        and "moveItemStackTo(current,0,1,false)" in menu,
    "registered_menu_and_screen": "FLICKER_HABITAT = AMRegistries.MENU_TYPES.register" in types
        and "MenuScreens.register(AMMenuTypes.FLICKER_HABITAT.get()" in client,
    "jar_capture_affinity_real": "putString(AFFINITY,affinity)" in jar
        and "validAffinity(affinity)" in jar,
    "real_flicker_entity_synced": "EntityDataAccessor<Integer>" in entity
        and "getFlickerAffinity()" in entity,
    "flicker_registered": 'ENTITY_TYPES.register("flicker"' in reg,
    "lure_real_tick": "FlickerLureBlockEntity.tick(world,pos,lureTile)" in block,
    "lure_needs_redstone_and_power": "hasNeighborSignal(pos)" in lure
        and "EtheriumNetwork.take(level,pos,20)" in lure,
    "lure_real_inventory_capture": "extractItem(slot,1,true)" in lure
        and "extractItem(slot,1,false)" in lure
        and "returnJar(inventory,slot,filled,level,pos)" in lure,
    "historic_assets": (assets/"gui/flicker_habitat.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
        and (assets/"item/flicker_jar.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n",
    "eight_forge_gametests_defined": tests.count("@GameTest(")==8,
    "version": "mod_version=1.5.0-restored.115" in (root/"gradle.properties").read_text(encoding="utf-8")
}
fail=[name for name,ok in checks.items() if not ok]
if fail:
    raise RuntimeError("CP6 v1.15 source gate FAILED: "+", ".join(fail))
evidence={
    "version":"1.5.0-restored.115",
    "static_checks":checks,
    "forge_gametests_defined_this_sprint":8,
    "forge_gametests_executed_this_sprint":0,
    "forge_java17_build_confirmed":False,
    "dedicated_server_confirmed":False,
    "full_original_model_animation":False,
    "full_habitat_upgrade_affinity_parity":False,
    "historical_original_jar_used":"ArsMagica2-1.10.2-1.5.1-19.jar"
}
(root/"cp6_v115_source_evidence.json").write_text(json.dumps(evidence,indent=2)+"\n",encoding="utf-8")
print("PASS CP6 v1.15: 16 Java source/asset checks; eight new in-world GameTests defined, NOT run")
