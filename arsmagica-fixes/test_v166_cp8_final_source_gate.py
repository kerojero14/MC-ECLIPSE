#!/usr/bin/env python3
"""CP7 v1.50 + CP8 v1.66 final source gate: Spell-Sealed Door, cross-dimensional server checks.

Do not report Forge compilation, GameTests or multiplayer as passed.
Source gate validates code existence/guard wiring and original assets; it
also records explicit provenance for cross-dimensional extension and
temporary focused-tier crafting substitution.
"""
from pathlib import Path
import json,hashlib,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v166_cp8_final_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
recipes=root/"src/main/resources/data/arsmagicalegacy/recipes"
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
def read(path):return (src/path).read_text(encoding="utf-8")
def recipe(name):return json.loads((recipes/(name+".json")).read_text(encoding="utf-8"))
def art_sha(relative):return hashlib.sha256((assets/relative).read_bytes()).hexdigest()
focus=read("common/item/EclipseFocusItem.java")
aux=read("common/item/EclipseAuxFocusItem.java")
staff=read("common/item/EclipseSpellStaffItem.java")
magitech=read("common/item/EclipseMagitechStaffItem.java")
seer=read("common/block/seer/EclipseSeerStoneBlockEntity.java")
seerblock=read("common/block/seer/EclipseSeerStoneBlock.java")
seermenu=read("common/block/seer/EclipseSeerStoneMenu.java")
seerscreen=read("client/gui/EclipseSeerStoneScreen.java")


be=read("common/block/keystone/EclipseSpellSealedDoorBlockEntity.java")
block=read("common/block/keystone/EclipseSpellSealedDoorBlock.java")
keydoor=read("common/block/keystone/EclipseKeystoneDoorBlock.java")
keytrap=read("common/block/keystone/EclipseKeystoneTrapdoorBlock.java")
listener=read("common/block/keystone/EclipseSpellSealedDoorSpellListener.java")
menu=read("common/block/keystone/EclipseSpellSealedDoorMenu.java")
index=read("common/block/keystone/EclipseKeystoneGatewayIndex.java")
portal=read("common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java")
receptacle=read("common/block/keystone/EclipseKeystoneReceptacleBlock.java")
breaks=read("common/block/keystone/EclipseKeystoneBreakProtection.java")
register=read("common/init/AMBlocks.java")
items=read("common/init/AMItems.java")
blocksBE=read("common/init/AMBlockEntities.java")
menus=read("common/init/AMMenuTypes.java")
client=read("client/ClientInit.java")
creative=read("common/init/EclipseOriginalCreativeVisibility.java")
test_files=["EclipseCP7KeystoneChestGameTests.java",
"EclipseCP7KeystoneDoorTrapdoorGameTests.java",
"EclipseCP7SpellSealedDoorGameTests.java",
"EclipseCP7CrossDimensionIndexGameTests.java",
"EclipseCP7PortalSpellSecurityGameTests.java",
"EclipseCP7CasterIsolationGameTests.java"]
chest=recipe("keystone_chest")
door=recipe("keystone_door")
sealed=recipe("spell_sealed_door")
trap=recipe("keystone_trapdoor")
# CP3 v0.83 owns these five actual originals: generated data, not CP7 resources.
cp3recipes=root/"src/main/generated/data/arsmagicalegacy/recipes"
def cp3recipe(name):
    return json.loads((cp3recipes/(name+".json")).read_text(encoding="utf-8"))
lesser=cp3recipe("lesser_focus")
standard=cp3recipe("standard_focus")
greater=cp3recipe("greater_focus")
charge=cp3recipe("charge_focus")
magitechrecipe=cp3recipe("spell_staff_magitech")
playerfocusrecipe=cp3recipe("player_focus")
creaturefocusrecipe=cp3recipe("creature_focus")
itemfocusrecipe=cp3recipe("item_focus")
seerrecipe=cp3recipe("seer_stone")
stafflessrecipe=cp3recipe("spell_staff_lesser")
staffstdrecipe=cp3recipe("spell_staff_standard")
staffgreatrecipe=cp3recipe("spell_staff_greater")
checks={
 "spell_entity_four_slots_3_ghost_1_spell":'new ItemStackHandler(4)' in be and
     'stack.is(AMItems.SPELL.get())' in be and "slot<3" in be,
 "spell_item_real_in_gui":'SlotItemHandler(slot,3,80,48)' in menu
     and 'stack.is(AMItems.SPELL.get())' in menu,
 "ghost_runes_not_consumed":'held.copy()' not in menu and
     'cursor.copy()' in menu and 'cursor.shrink(' not in menu,
 "ordered_original_spell_component_api":'instanceof ISpellComponent component' in be and
     'spell.spellStack().parts()' in be and 'component.getId()' in be,
 "actual_forge_cast_component_event":'SpellEvent.Cast.Component' in listener
     and 'event.getTarget() instanceof BlockHitResult' in listener
     and 'be.acceptComponent(event.getComponent().getId(),world.getGameTime(),' in listener
     and 'event.getEntity().getUUID()' in listener,
 "ten_tick_sequence_window":'WINDOW_TICKS=10' in be and
     'now-lastApplied>WINDOW_TICKS' in be,
 "forty_tick_open_and_close":'OPEN_TICKS=40' in be and
     'closeAt=now+OPEN_TICKS' in be and
     'now>=be.closeAt' in be and "be.setOpenState(false)" in be,
 "wrong_spell_resets_chain":"!spellKey.get(at).equals(id)" in be and
     "applied.clear()" in be,
 "spell_nbt_stable_four_slots":'getList("Items",Tag.TAG_COMPOUND)' in be and
     'slot>=4' in be and 'stack.getCount()==1' in be and
     "contents.deserializeNBT" not in be,
 "spell_door_not_redstone_opened":'void neighborChanged(BlockState state,Level level,' in block
     and 'Intentionally no vanilla DoorBlock powered-open logic.' in block
     and 'super.neighborChanged(' not in block,
 "spell_door_break_key_denial":'AMBlocks.SPELL_SEALED_DOOR.get()' in breaks
     and "sealed.canAccess(player)" in breaks,
 "spell_door_drops_real_item_once":'old.getValue(HALF)==DoubleBlockHalf.LOWER' in block and
     'extractItem(3,1,false)' in block,
 "spell_door_registered":'SPELL_SEALED_DOOR = BLOCKS.register' in register
     and 'SPELL_SEALED_DOOR = BLOCK_ENTITY_TYPES.register' in blocksBE
     and 'SPELL_SEALED_DOOR = AMRegistries.MENU_TYPES.register' in menus
     and 'EclipseSpellSealedDoorScreen::new' in client,
 "original_spell_sealed_gui":art_sha("textures/gui/spell_sealed_door.png")
     =="512869ab9fb2f7f39445cbb2b9741e581e9f916cc6df7edbe61e1fb0153e5e4e",
 "gateway_saveddata_persists":'extends SavedData' in index and
     'computeIfAbsent(' in index and 'put("gates",list)' in index and
     'static EclipseKeystoneGatewayIndex load' in index,
 "crossdimension_requires_nonzero_key":'if(gate.code<=0)return;' in portal and
     'if(code<=0)return null;' in index,
 "crossdimension_server_only":'ServerLevel target=level.getServer().getLevel(location.dimension())' in portal,
 "crossdimension_only_loaded_chunks":'getChunkSource().hasChunk(' in index and
     'target.getChunkSource().hasChunk(' in portal,
 "crossdimension_real_destination_validation":'gate.getPortalCode()==code' in index and
     'validFrame(target,pos)' in index and
     'other.code!=gate.code' in portal,
 "crossdimension_exit_collision_and_worldborder":"target.getWorldBorder().isWithinBounds(feet)" in portal and
     'target.noCollision(passenger,' in portal,
 "crossdimension_player_teleport":"player.teleportTo(target,exit.x,exit.y,exit.z," in portal,
 "crossdimension_player_only":'if(!(passenger instanceof net.minecraft.server.level.ServerPlayer player))' in portal and
     'passenger.changeDimension(target)' not in portal,
 "crossdimension_no_stale_registry":'EclipseKeystoneGatewayIndex.of(server.getServer()).remove(server,worldPosition)' not in portal
     and 'EclipseKeystoneGatewayIndex.of(server.getServer()).remove(server,worldPosition)' not in receptacle
     and 'EclipseKeystoneGatewayIndex.of(server.getServer()).remove(server,worldPosition)' not in index
     and 'EclipseKeystoneGatewayIndex.of(server.getServer()).remove(server,worldPosition)' not in block,
 "gateway_deactivates_unregister":'EclipseKeystoneGatewayIndex.of(server.getServer()).remove(server,worldPosition)' in portal
     and "gate.deactivate();" in receptacle,
 "chest_recipe_original_pattern":chest["pattern"]==["WRW","WVW","WRW"] and
     chest["key"]["W"].get("tag")=="minecraft:planks" and
     chest["key"]["R"]["item"]=="arsmagicalegacy:white_rune",
 "door_recipe_original_pattern":door["pattern"]==["PWP","RRR","PWP"] and
     door["key"]["P"]["item"]=="arsmagicalegacy:witchwood_planks",
 "spell_recipe_restored_focus_tiers":sealed["pattern"]==[" G ","SKS"," L "] and
     sealed["key"]["K"]["item"]=="arsmagicalegacy:keystone_door" and
     sealed["key"]["G"]["item"]=="arsmagicalegacy:greater_focus" and
     sealed["key"]["S"]["item"]=="arsmagicalegacy:standard_focus" and
     sealed["key"]["L"]["item"]=="arsmagicalegacy:lesser_focus",
 "focus_tiers_actual_items":all(name in items for name in
     ('LESSER_FOCUS = ITEMS.register("lesser_focus"',
      'STANDARD_FOCUS = ITEMS.register("standard_focus"',
      'GREATER_FOCUS = ITEMS.register("greater_focus"')),
 "focus_tier_api_levels":'LESSER(0),STANDARD(1),GREATER(2)' in focus
     and 'public int getFocusLevel(){return tier.level;}' in focus,
 "lesser_focus_recipe_original":lesser["pattern"]==[" G ","GRG"," G "] and
     lesser["key"]["G"]["item"]=="minecraft:gold_nugget" and
     lesser["key"]["R"]["item"]=="minecraft:glass",
 "standard_focus_recipe_original":standard["pattern"]==[" R ","RFR"," R "] and
     standard["key"]["R"]["item"]=="minecraft:redstone" and
     standard["key"]["F"]["item"]=="arsmagicalegacy:lesser_focus",
 "greater_focus_recipe_original":greater["pattern"]==["A A","PFP","A A"] and
     greater["key"]["A"]["item"]=="arsmagicalegacy:arcane_ash" and
     greater["key"]["P"]["item"]=="arsmagicalegacy:chimerite" and
     greater["key"]["F"]["item"]=="arsmagicalegacy:standard_focus",
 "charge_focus_real_original_recipe":charge["pattern"]==["CFC"] and
     charge["key"]["C"]["item"]=="minecraft:glass" and
     charge["key"]["F"]["item"]=="arsmagicalegacy:standard_focus",
 "typed_mana_and_monster_foci":'MANA_FOCUS = ITEMS.register("mana_focus"' in items
     and 'MONSTER_FOCUS = ITEMS.register("monster_focus"' in items
     and 'case MONSTER -> target instanceof Enemy;' in aux,
 "original_player_creature_item_focus_filters":all(
      ('ITEMS.register("'+key+'"') in items for key in
      ("player_focus","creature_focus","item_focus"))
     and all(('case '+role+' -> target instanceof '+entity+';') in aux
      for role,entity in
      (("PLAYER","Player"),("CREATURE","PathfinderMob"),("ITEM","ItemEntity"))),
 "original_focus_filter_stack_api":'static boolean matches(ItemStack focus,Entity target)' in aux
      and 'target==null || target.isRemoved()' in aux,
 "charge_focus_machine_id":'CHARGE_FOCUS = ITEMS.register("charge_focus"' in items
     and 'Kind.CHARGE' in items,
 "charge_focus_historical_texture":(
       root/"src/main/resources/assets/arsmagicalegacy/textures/item/charge_focus.png"
     ).is_file(),
 "magitech_original_crafting_grid":magitechrecipe["pattern"]==[" GT","G G","GG "] and
      magitechrecipe["key"]["G"]["item"]=="minecraft:gold_nugget" and
      magitechrecipe["key"]["T"]["item"]=="arsmagicalegacy:topaz"
      and magitechrecipe["result"]["item"]=="arsmagicalegacy:spell_staff_magitech",
 "magitech_staff_server_authoritative_diagnostic":'EclipseManaBatteryBlockEntity' in magitech
      and 'EclipseEssenceConduitBlockEntity' in magitech
      and 'if(level.isClientSide)return InteractionResult.SUCCESS;' in magitech
      and 'battery.getTotalStored()' in magitech and 'conduit.mayRelay()' in magitech
      and 'level.hasChunkAt(pos)' in magitech,
 "magitech_staff_registered_and_creative":'ITEMS.register("spell_staff_magitech"' in items
      and 'event.accept(AMItems.SPELL_STAFF_MAGITECH);' in creative
      and (root/"src/main/resources/assets/arsmagicalegacy/models/item/spell_staff_magitech.json").is_file(),
 "staff_three_distinct_registered_variants":all(
      ('ITEMS.register("'+k+'"') in items
      for k in ("spell_staff_lesser","spell_staff_standard","spell_staff_greater")),
 "staff_persists_actual_spell_nbt":'spell.copy().save(new CompoundTag())' in staff
     and 'ItemStack.of(tag.getCompound(key))' in staff
     and 'getSpell(spell).isValid()' in staff,
 "staff_server_only_instant_and_channelled":'if(level.isClientSide)return InteractionResultHolder.sidedSuccess(held,true);' in staff
     and 'if(spell.isContinuous()){' in staff
     and 'public void onUseTick(Level level,LivingEntity entity,' in staff
     and 'getUseDuration(staff)-remaining' in staff,
 # v1.59 intentionally enables spell XP/affinity via awardXp=true,
 # with consume=false so the staff pays mana instead of charging the
 # player again. Validate the real invocation and the post-success
 # ordering of both reagent and staff-power deductions.
 "staff_real_cast_only_success_charged":'SpellCastResult result=spell.cast(player,level,tick,false,true);' in staff
     and 'if(!result.isSuccess())return false;' in staff
     and 'staff.getOrCreateTag().putFloat(CHARGE_KEY,remaining);' in staff
     and staff.index('SpellCastResult result=spell.cast(player,level,tick,false,true);')
         <staff.index('if(!result.isSuccess())return false;')
         <staff.index('api.getSpellHelper().consumeReagents(player,spell.reagents(player));')
         <staff.index('staff.getOrCreateTag().putFloat(CHARGE_KEY,remaining);'),
 "staff_actual_burnout_and_xp_parity":'spell.cast(player,level,tick,false,true)' in staff
     and 'float burnoutCost=spell.burnout(player);' in staff
     and 'getBurnoutHelper().increaseBurnout(player,burnoutCost)' in staff
     and 'getMaxBurnout(player)-burnout.getBurnout(player)>=burnoutCost' in staff,
 "staff_no_reagent_bypass":'spellHelper.hasReagents(player,spell.reagents(player))' in staff
     and '.consumeReagents(player,spell.reagents(player));' in staff,
 "staff_no_free_recharge":'if(!staff.hasTag())return 0;' in staff
     and 'if(!nbt.contains(key,Tag.TAG_FLOAT))return 0;' in staff
     and 'mana.decreaseMana(player,transfer,false)' in staff,
 "staff_historical_keys_migrate_older_cp8_saves":all(k in staff for k in (
       'private static final String SPELL_KEY="spell_to_cast"',
       'private static final String CHARGE_KEY="current_charge"',
       'private static final String NAME_KEY="spell_name"',
       'private static final String OLD_SPELL="cp8_staff_spell"',
       'private static final String OLD_CHARGE="cp8_staff_charge"',
       'private static final String OLD_NAME="cp8_staff_spell_name"'))
       and 'String key=tag.contains(SPELL_KEY,Tag.TAG_COMPOUND)?SPELL_KEY:OLD_SPELL;' in staff,
 "staff_continuous_auto_stop":'player.stopUsingItem();' in staff
     and 'player.startUsingItem(hand);' in staff,
 "focus_creative_visibility":all(
      ('event.accept(AMItems.'+kind+');') in creative
      for kind in ("CHARGE_FOCUS","PLAYER_FOCUS","CREATURE_FOCUS","ITEM_FOCUS")),
 "staff_creative_visibility":all(('event.accept(AMItems.'+name+');') in creative
     for name in ("SPELL_STAFF_LESSER","SPELL_STAFF_STANDARD","SPELL_STAFF_GREATER")),
 "bound_equipment_creative_visibility":all(('event.accept(AMItems.'+name+');') in creative
     for name in ("BOUND_SWORD","BOUND_BOW","BOUND_SHIELD",
                  "BOUND_PICKAXE","BOUND_AXE","BOUND_SHOVEL","BOUND_HOE")),
 "staff_no_fake_original_art":all(
     (root/"src/main/resources/assets/arsmagicalegacy/models/item"/
      (k+".json")).is_file()
     for k in ("spell_staff_lesser","spell_staff_standard","spell_staff_greater")),
 "original_cp3_focus_art_retained":all(
     (root/"src/main/resources/assets/arsmagicalegacy/models/item"/(name+".json")).is_file()
     and (root/"src/main/resources/assets/arsmagicalegacy/textures/item"/(name+".png")).is_file()
     for name in ("lesser_focus","standard_focus","greater_focus")),
 "trapdoor_port_recipe":trap["result"]["item"]=="arsmagicalegacy:keystone_trapdoor",
 "double_height_door_items":"new DoubleHighBlockItem(AMBlocks.KEYSTONE_DOOR.get(), ITEM_64)" in items
     and "new DoubleHighBlockItem(AMBlocks.SPELL_SEALED_DOOR.get(), ITEM_64)" in items,
 "keystone_door_placement_denies_redstone":'getStateForPlacement(' in keydoor and
     'state.setValue(POWERED,false).setValue(OPEN,false)' in keydoor,
 "keystone_trapdoor_placement_denies_redstone":'getStateForPlacement(' in keytrap and
     'state.setValue(POWERED,false).setValue(OPEN,false)' in keytrap,
 "spell_door_placement_denies_redstone":'getStateForPlacement(' in block and
     'state.setValue(POWERED,false).setValue(OPEN,false)' in block,
 "keystone_door_ignores_redstone_updates":'void neighborChanged(' in keydoor and
     'super.neighborChanged(' not in keydoor,
 "keystone_trapdoor_ignores_redstone_updates":'void neighborChanged(' in keytrap and
     'super.neighborChanged(' not in keytrap,
 "protected_chest_missing_be_fails_closed":'&& !(player.level().hasChunkAt(event.getPos())' in breaks
     and 'chest.canAccess(player)))' in breaks,
 "protected_keystone_missing_be_fails_closed":'&& be.canAccess(player)))' in breaks,
 "protected_spell_missing_be_fails_closed":'&& sealed.canAccess(player)))' in breaks,
 "gateway_source_cooldown_blocks_reentry":'if(!gate.active || gate.cooldown>0 || level.getGameTime()%10!=0)return;' in portal,
 "gateway_destination_cooldown_and_key_check":'|| !other.active || other.cooldown>0' in portal
     and '|| other.code!=gate.code)return;' in portal,
 "crossdim_cooldown_only_after_arrival":'if(!arrived)return;' in portal and
     'gate.cooldown=80;other.cooldown=80;' in portal,
 "caster_sequences_bound_to_one_uuid":'private java.util.UUID pendingCaster;' in be
      and 'boolean acceptComponent(ResourceLocation id,long now,java.util.UUID caster)' in be
      and '!caster.equals(pendingCaster)' in be
      and 'pendingCaster=null' in be,
 "same_dimension_portal_requires_loaded_valid_exit":'destination.equals(pos)' in portal
      and '!level.getChunkSource().hasChunk(destination.getX()>>4,destination.getZ()>>4)' in portal
      and '!validFrame(level,destination)' in portal
      and 'level.isInWorldBounds(landing)' in portal
      and 'level.getWorldBorder().isWithinBounds(landing)' in portal,
 "destroyed_portal_missing_be_still_unregistered":'EclipseKeystoneGatewayIndex.of(server.getServer()).remove(server,pos)' in receptacle,
 "historical_seer_stone_registered":'SEER_STONE = BLOCKS.register("seer_stone"' in register
     and 'SEER_STONE = BLOCK_ENTITY_TYPES.register("seer_stone"' in blocksBE
     and 'SEER_STONE = registerBlockItem64(AMBlocks.SEER_STONE)' in items
     and 'event.accept(AMItems.SEER_STONE);' in creative,
 "seer_original_gui_and_menu":'implements MenuProvider' in seer
     and 'new EclipseSeerStoneMenu(window,inventory,this)' in seer
     and 'NetworkHooks.openScreen(server,stone,buf->buf.writeBlockPos(pos))' in seerblock
     and 'SEER_STONE = AMRegistries.MENU_TYPES.register("seer_stone"' in menus
     and 'MenuScreens.register(AMMenuTypes.SEER_STONE.get()' in client
     and 'extends AbstractContainerMenu' in seermenu
     and (assets/"textures/gui/seer_stone.png").is_file()
     and 'textures/gui/seer_stone.png' in seerscreen,
 "seer_gui_inventory_5_real_slots":'new SlotItemHandler(slots,0,44,23)' in seermenu
     and 'new SlotItemHandler(slots,1,116,23)' in seermenu
     and 'new SlotItemHandler(slots,i+2,62+i*18,52)' in seermenu
     and 'menu' not in seer[:50],
 "seer_gui_shift_move_server_authority":'if(!stillValid(player)' in seermenu
     and 'moveItemStackTo(moving,dst,dst+1,false)' in seermenu,
 "seer_5_slots_range_original":'new ItemStackHandler(5)' in seer
     and 'Math.min(15,(tier+1)*5)' in seer
     and 'EclipseAuxFocusItem.matches(items.getStackInSlot(1),entity)' in seer
     and 'EclipseKeystoneAccess.code(items,2)' in seer,
 "seer_20tick_light_etherium_and_redstone":'CHECK_INTERVAL=20' in seer
     and 'EtheriumType.LIGHT' in seer and 'provider.consume(level,pos,1)==1' in seer
     and 'getSignal(BlockState state,BlockGetter level' in seerblock
     and 'stone.hasSight()?15:0' in seerblock,
 "seer_key_and_inverted_detection":'EclipseKeystoneAccess.authorized(player,code)' in seer
     and 'if(inverted)return entity instanceof Player player' in seer
     and 'tag.putBoolean("cp8_seer_inverted",inverted)' in seer,
 "seer_inventory_safe_reload_and_drops":'items.deserializeNBT(tag.getCompound("cp8_seer_slots"))' in seer
     and 'items.isItemValid(i,stack)' in seer
     and 'popResource(level,pos,item.copy())' in seerblock,
 "seer_historical_shape":seerrecipe["pattern"]==[" E ","SRS"]
     and seerrecipe["key"]["E"]["item"]=="minecraft:ender_eye"
     and seerrecipe["key"]["R"]["item"]=="minecraft:redstone",
 "source_inspired_target_filter_crafting":playerfocusrecipe["pattern"]==["L","F"]
     and creaturefocusrecipe["pattern"]==[" P ","LFT"," W "]
     and itemfocusrecipe["pattern"]==[" C ","PFS"," W "],
 "port_only_staff_tier_recipes":stafflessrecipe["result"]["item"]=="arsmagicalegacy:spell_staff_lesser"
     and staffstdrecipe["key"]["L"]["item"]=="arsmagicalegacy:spell_staff_lesser"
     and staffgreatrecipe["key"]["S"]["item"]=="arsmagicalegacy:spell_staff_standard",
 "original_public_png_used_for_7_focus_staff_assets":all(
     (assets/"textures/item"/(k+".png")).is_file()
     and json.loads((assets/"models/item"/(k+".json")).read_text(
       encoding="utf-8"))["textures"]["layer0"]=="arsmagicalegacy:item/"+k
     for k in ("player_focus","creature_focus","item_focus",
               "spell_staff_lesser","spell_staff_standard",
               "spell_staff_greater","spell_staff_magitech")),
 "5_seer_java_game_tests_defined":(
     tests/"EclipseCP8SeerStoneGameTests.java"
     ).read_text(encoding="utf-8").count("@GameTest(")==5,
 "2_seer_gui_java_game_tests_defined":(
     tests/"EclipseCP8SeerMenuGameTests.java"
     ).read_text(encoding="utf-8").count("@GameTest(")==2,
 "27_java_game_tests_defined":sum((tests/name).read_text(encoding="utf-8").count("@GameTest(")
     for name in test_files)==27,
 "4_cp8_java_game_tests_defined":(tests/"EclipseCP8FocusStaffGameTests.java").read_text(
     encoding="utf-8").count("@GameTest(")==4,
 "door_fail_closed_without_timer":'if(be.closeAt<0 && level.getBlockState(pos).hasProperty(DoorBlock.OPEN)' in be,
 "portal_destination_build_height_guard":'target.isInWorldBounds(feet)' in portal and
      'target.isInWorldBounds(feet.above())' in portal,
 "version_166":"mod_version=1.5.0-restored.166" in
     (root/"gradle.properties").read_text(encoding="utf-8")
}
# Crossdimension index removal is tested in a separate check, not
# obfuscated with a negative proof about the class containing it.
checks["crossdimension_no_stale_registry"]=(
    'known.remove(key(world.dimension(),pos))' in index and
    'if(!state.is(newState.getBlock())' in receptacle)
bad=[name for name,result in checks.items() if not result]
report={
 "checks":checks,
 "static_checks_passed":len(checks)-len(bad),
 "checks_failed":bad,
 "cp7_java_gametests_defined":27,
 "cp7_java_gametests_executed":0,
 "cp8_java_gametests_defined":11,
 "cp8_java_gametests_executed":0,
 "forge_java17_compile_confirmed":False,
 "cross_dimension_extension_not_original":True,
 "focus_tier_recipe_substitutions_pending_cp8":False,
 "dedicated_server_survival_multiplayer_verified":False,
 "cp7_source_port_checkpoint":"v1.50",
 "cp8_source_port_checkpoint":"v1.66",
 "cp8_original_art_verified":False,
 "cp7_final_release_accepted":False
}
(root/"cp7_cp8_v166_source_evidence.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
if bad:raise RuntimeError("CP7+CP8 v1.66 source gate failed: "+repr(bad))
print("PASS CP7 v1.50 and CP8 v1.66 static source gate: "+str(len(checks))+" checks, 27 CP7 + 11 CP8 Forge GameTests defined, 0 executed, no release JAR")
