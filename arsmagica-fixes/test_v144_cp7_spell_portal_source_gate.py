#!/usr/bin/env python3
"""CP7 v1.44 - static source/asset/crafting/security gate.

It verifies the Java code that v1.39–1.43 wrote into the actual 1.20.1
checkout. Source checks are not Java compilation, GameTest execution,
Survival/MultiPlayer testing or evidence of a safe finished release.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v144_cp7_spell_portal_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
recipes=root/"src/main/resources/data/arsmagicalegacy/recipes"
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
def read(p):return (java/p).read_text(encoding="utf-8")
def recipe(p):return json.loads((recipes/(p+".json")).read_text(encoding="utf-8"))
be=read("common/block/keystone/EclipseSpellSealedDoorBlockEntity.java")
block=read("common/block/keystone/EclipseSpellSealedDoorBlock.java")
listener=read("common/block/keystone/EclipseSpellSealedDoorSpellListener.java")
menu=read("common/block/keystone/EclipseSpellSealedDoorMenu.java")
screen=read("client/gui/EclipseSpellSealedDoorScreen.java")
index=read("common/block/keystone/EclipseKeystoneGatewayIndex.java")
gate=read("common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java")
menu_types=read("common/init/AMMenuTypes.java")
items=read("common/init/AMItems.java")
blocks=read("common/init/AMBlocks.java")
entities=read("common/init/AMBlockEntities.java")
client=read("client/ClientInit.java")
break_guard=read("common/block/keystone/EclipseKeystoneBreakProtection.java")
chest=recipe("keystone_chest")
door=recipe("keystone_door")
spell=recipe("spell_sealed_door")
trap=recipe("keystone_trapdoor")
counts=[(tests/n).read_text(encoding="utf-8").count("@GameTest(") for n in (
    "EclipseCP7KeystoneChestGameTests.java",
    "EclipseCP7KeystoneDoorTrapdoorGameTests.java",
    "EclipseCP7SpellSealedDoorGameTests.java",
    "EclipseCP7CrossDimensionIndexGameTests.java")]
checks={
"four_slots_original":"new ItemStackHandler(4)" in be
    and 'slot<3 ? stack.getItem() instanceof ColoredRuneItem' in be
    and 'stack.is(AMItems.SPELL.get())' in be,
"spell_components_from_valid_real_item":'spell.spellStack().parts()' in be
    and 'instanceof ISpellComponent' in be
    and 'spell.isValid()' in be,
"spell_events_actual_block_hit":'SpellEvent.Cast.Component' in listener
    and 'instanceof BlockHitResult hit' in listener
    and 'world.getBlockEntity(pos)' in listener,
"spell_sequence_timeout_and_open":"WINDOW_TICKS=10" in be
    and "OPEN_TICKS=40" in be
    and "now-lastApplied>WINDOW_TICKS" in be
    and 'closeAt=now+OPEN_TICKS' in be,
"spell_wrong_sequence_rejected":'applied.clear()' in be
    and '!spellKey.get(at).equals(id)' in be,
"spell_door_closes_automatically":"be.setOpenState(false)" in be
    and "now>=be.closeAt" in be,
"spell_door_no_redstone_bypass":block.count('void neighborChanged(')==1
    and 'if(!player.isShiftKeyDown())return InteractionResult.CONSUME;' in block,
"spell_door_ghost_slots_and_real_spell":'SlotItemHandler(slot,i,62+i*18,8)' in menu
    and 'SlotItemHandler(slot,3,80,48)' in menu
    and 'copy.setCount(1)' in menu,
"spell_door_denies_unauthorized_open_and_break":'be.canAccess(player)' in block
    and 'EclipseSpellSealedDoorBlockEntity' in break_guard
    and 'event.setCanceled(true)' in break_guard,
"spell_door_nbt_safe":'slot>=4' in be
    and 'Math.min(entries.size(),16)' in be
    and 'contents.serializeNBT()' in be,
"spell_door_safe_drop":'extractItem(3,1,false)' in block,
"spell_door_registered":all(k in s for k,s in (
    ("SPELL_SEALED_DOOR",items),("SPELL_SEALED_DOOR",blocks),
    ("SPELL_SEALED_DOOR",entities),("SPELL_SEALED_DOOR",menu_types))),
"spell_door_client_screen":'EclipseSpellSealedDoorScreen::new' in client
    and 'textures/gui/spell_sealed_door.png' in screen
    and (assets/"textures/gui/spell_sealed_door.png").is_file(),
"cross_dimension_saved_data":"extends SavedData" in index
    and "computeIfAbsent(" in index
    and 'entry.putString("dimension"' in index
    and 'ResourceKey.create(Registries.DIMENSION,id)' in index,
"cross_dimension_no_force_load":'getChunkSource().hasChunk(' in index
    and 'getChunkSource().hasChunk(' in gate
    and 'target.getBlockEntity(' in gate,
"cross_dimension_needs_real_nonzero_code":'if(code<=0)return null' in index
    and 'if(gate.code<=0)return;' in gate,
"cross_dimension_revalidates_target":'gate.isActive() && gate.getPortalCode()==code' in index
    and 'validFrame(target,pos)' in index
    and 'other.code!=gate.code' in gate,
"cross_dimension_player_permission":'!gate.canPlayerAccess(player)' in gate
    and '!other.canPlayerAccess(player)' in gate,
"cross_dimension_safe_landing":'target.getWorldBorder().isWithinBounds(feet)' in gate
    and 'target.noCollision(passenger' in gate,
"cross_dimension_server_player_only":'if(!(passenger instanceof net.minecraft.server.level.ServerPlayer player))' in gate
    and 'boolean arrived=player.teleportTo(target' in gate
    and 'passenger.changeDimension(' not in gate,
"cross_dimension_preserves_same_dim":'BlockPos destination=findDestination(level,pos,gate.code)' in gate
    and 'if(destination!=null){' in gate,
"chest_recipe_original":chest["pattern"]==["WRW","WVW","WRW"]
    and chest["key"]["W"].get("tag")=="minecraft:planks",
"door_recipe_original":door["pattern"]==["PWP","RRR","PWP"]
    and door["key"]["P"]["item"]=="arsmagicalegacy:witchwood_planks",
"spell_recipe_annotated_port":spell["pattern"]==[" G ","SKS"," L "]
    and spell["key"]["K"]["item"]=="arsmagicalegacy:keystone_door",
"trap_recipe_port":"keystone_trapdoor" in trap["result"]["item"],
"double_height_items":'new DoubleHighBlockItem(AMBlocks.KEYSTONE_DOOR.get()' in items
    and 'new DoubleHighBlockItem(AMBlocks.SPELL_SEALED_DOOR.get()' in items,
"forge_cp7_21_tests_defined":counts==[6,6,6,3],
"no_secret_runtime_claim":"mod_version=1.5.0-restored.143" in
    (root/"gradle.properties").read_text(encoding="utf-8")
}
bad=[key for key,value in checks.items() if not value]
(root/"cp7_v144_source_evidence.json").write_text(json.dumps({
 "checks":checks,
 "static_checks_passed":len(checks)-len(bad),
 "static_checks_failed":bad,
 "forge_tests_defined":sum(counts),
 "forge_tests_executed":0,
 "forge_compiled":False,
 "survival_verified":False,
 "cross_dimension_multiplayer_verified":False,
 "original_spell_focus_tiers_available":False,
 "release_jar_built":False,
 "cp7_release_accepted":False
},indent=2)+"\n",encoding="utf-8")
if bad:raise RuntimeError("CP7 v1.44 STATIC GATE FAILED: "+", ".join(bad))
print("CP7 v1.44: 28 static security/source/recipe checks, 21 Java GameTests staged; no Forge/runtime success claimed")
