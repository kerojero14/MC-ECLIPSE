#!/usr/bin/env python3
"""CP7 v1.38 - static source and resource gate; NOT a Forge runtime test.

Inspect the actually patched Java source/resources, ensure 27+3 physical/
ghost slot fidelity, key matching and no hopper bypass, original screen
art, two-block door, trapdoor, NBT restrictions and 12 GameTests staged.
"""
from pathlib import Path
import json,hashlib,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v138_cp7_keystone_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1]);j=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
res=root/"src/main/resources/assets/arsmagicalegacy"
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
def source(path):return (j/path).read_text(encoding="utf-8")
def hash_file(path):
    p=res/path
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
chest=source("common/block/keystone/EclipseKeystoneChestBlockEntity.java")
chestMenu=source("common/block/keystone/EclipseKeystoneChestMenu.java")
access=source("common/block/keystone/EclipseKeystoneAccess.java")
door=source("common/block/keystone/EclipseKeystoneDoorBlock.java")
trap=source("common/block/keystone/EclipseKeystoneTrapdoorBlock.java")
lock=source("common/block/keystone/EclipseKeystoneLockBlockEntity.java")
lockMenu=source("common/block/keystone/EclipseKeystoneLockMenu.java")
protection=source("common/block/keystone/EclipseKeystoneBreakProtection.java")
blocks=source("common/init/AMBlocks.java")
entities=source("common/init/AMBlockEntities.java")
menus=source("common/init/AMMenuTypes.java")
client=source("client/ClientInit.java")
doorState=json.loads((res/"blockstates/keystone_door.json").read_text(encoding="utf-8"))
trapState=json.loads((res/"blockstates/keystone_trapdoor.json").read_text(encoding="utf-8"))
tests=["EclipseCP7KeystoneChestGameTests.java",
       "EclipseCP7KeystoneDoorTrapdoorGameTests.java"]
checks={
 "chest_27_storage_3_ghost":"STORAGE=27,RUNES=3,TOTAL=30" in chest
     and "new ItemStackHandler(TOTAL)" in chest
     and "getSlotLimit(int slot)" in chest,
 "chest_original_ghost_coordinates":"62+i*18,8" in chestMenu and
     "27+i" in chestMenu and "copy.setCount(1)" in chestMenu,
 "no_ghost_item_consumption":"cursor.copy()" in chestMenu and
     "cursor.shrink(" not in chestMenu,
 "chest_requires_key_in_inventory":"EclipseKeystoneAccess.authorized(player,getLockCode())" in chest
     and "player.getInventory().getContainerSize()" in access,
 "chest_not_hopper_exposed":"getCapability(" not in chest,
 "chest_saved_30_items_safely":"for(int i=0;i<Math.min(items.size(),64);i++)" in chest
     and 'int slot=entry.getByte("Slot")&255;' in chest
     and "slot>=TOTAL" in chest,
 "no_ghost_rune_drop_on_break":"slot<EclipseKeystoneChestBlockEntity.STORAGE" in
     source("common/block/keystone/EclipseKeystoneChestBlock.java"),
 "chest_break_canceled":"AMBlocks.KEYSTONE_CHEST.get()" in protection
     and "event.setCanceled(true)" in protection,
 "door_true_double_height":"extends DoorBlock implements EntityBlock" in door
     and "DoubleBlockHalf.LOWER" in door and "pos.below():pos" in door,
 "trapdoor_real_block":"extends TrapDoorBlock implements EntityBlock" in trap,
 "door_trap_key_at_any_inventory_slot":"EclipseKeystoneAccess.authorized(player,getLockCode())" in lock
     and "lock.canAccess(player)" in door and "lock.canAccess(player)" in trap,
 "door_trap_reject_unauthorized_break":"AMBlocks.KEYSTONE_DOOR.get()" in protection
     and "AMBlocks.KEYSTONE_TRAPDOOR.get()" in protection
     and "keyPos=keyPos.below()" in protection,
 "door_original_ghost_menu":"62+i*18,8" in lockMenu and
     "held.copy()" in lockMenu and "held.shrink(" not in lockMenu,
 "door_lock_nbt_reject_size":"for(int i=0;i<Math.min(16,entries.size());i++)" in lock
     and "slot>=3" in lock,
 "registry_blocks":all(k in blocks for k in ("KEYSTONE_CHEST","KEYSTONE_DOOR","KEYSTONE_TRAPDOOR")),
 "registry_block_entity":all(k in entities for k in ("KEYSTONE_CHEST","KEYSTONE_LOCK")),
 "menus_registered":"KEYSTONE_CHEST = AMRegistries.MENU_TYPES.register" in menus
     and "KEYSTONE_LOCK = AMRegistries.MENU_TYPES.register" in menus,
 "screens_registered":all(k in client for k in
     ("EclipseKeystoneChestScreen::new","EclipseKeystoneLockScreen::new")),
 "original_chest_gui":hash_file("textures/gui/keystone_chest.png")
     =="986418362322cae20388553d338701069ff07aea60265b2494e674810cc3c89b",
 "original_lock_gui":hash_file("textures/gui/keystone_lock.png")
     =="55f9ae996443d8ad6d01b5da56ab12cc97e3411d8e27161287cb4749006d8005",
 "original_door_animated_pngs":all(
     hash_file("textures/block/"+name+".png")==digest
     for name,digest in {
      "keystone_door_lower":"0355ddd81ba03a88936d68598559d047a8b19e34fea8ea2a5ccc21eadd65103a",
      "keystone_door_upper":"d52aff7e949c293745c2933a0bcaa07a1862325c7b5567de87d9d95ddda3ef29",
      "keystone_trapdoor":"53cc950858e5f3db509d536085ec73a59bdfe94c1694aaea9885d6539c171606"
     }.items()),
 "door_drop_only_lower_half":any(
      c.get("condition")=="minecraft:block_state_property" and
      c.get("properties",{}).get("half")=="lower"
      for c in json.loads((root/"src/main/resources/data/arsmagicalegacy/loot_tables/blocks/keystone_door.json").read_text(encoding="utf-8"))["pools"][0]["conditions"]),
 "door_64_states_trapdoor_32_states":len(doorState["variants"])==64 and len(trapState["variants"])==32,
 "forge_gametests_12_staged":sum(
     (test/n).read_text(encoding="utf-8").count("@GameTest(") for n in tests)==12,
 "version_138":"mod_version=1.5.0-restored.138" in
     (root/"gradle.properties").read_text(encoding="utf-8")
}
bad=[k for k,v in checks.items() if not v]
out=root/"cp7_v138_source_evidence.json"
out.write_text(json.dumps({"checks":checks,
   "static_checks_passed":len(checks)-len(bad),
   "static_checks_failed":bad,"forge_compiled":False,
   "game_tests_defined":12,"game_tests_executed":0,
   "cross_dimension_portals_implemented":False,
   "spell_sealed_door_implemented":False,
   "cp7_complete":False},indent=2)+"\n",encoding="utf-8")
if bad:raise RuntimeError("CP7 v1.38 SOURCE GATE FAILED: "+str(bad))
print("PASS CP7 v1.38: 25 static security/registry/resource checks, 12 unrun GameTests; CP7 NOT COMPLETE")
