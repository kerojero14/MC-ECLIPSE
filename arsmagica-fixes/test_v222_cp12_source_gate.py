#!/usr/bin/env python3
"""CP12 v2.22 STATIC SOURCE GATE – NOT A FORGE BUILD OR GAMEPLAY TEST.

Inspect the fully patched 1.20.1 checkout after v2.22:
 - original riding Air Sled (no fake air-only boots), true two-cube
   rotating client 3D model and real survival 30%-rare Guardian loot
 - original Magic Broom, NOT a mount; ten-slot NBT, pickup, chest
   transport with Forge IItemHandler and no duplicate partial transfers,
   owner's Crystal Wrench retrieval, original mob sprite and recipe
 - original Slipstream: full 50-block player column, look-to-ascend,
   consumed real Etherium from adjacent provider, exact air essence
   subtype recipe, saved 0.25-unit billing
 - 11 Forge GameTests DEFINED; NONE ACTUALLY EXECUTED.
Remaining SeerStone, Everstone, 9 Crystal Markers, dimension travel and
full-network Etherium transfer are NOT covered; CP12 stays PARTIAL.
"""
from pathlib import Path
import json,re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v222_cp12_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
gen=root/"src/main/generated/data/arsmagicalegacy"
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
read=lambda rel:(src/rel).read_text(encoding="utf-8")
entities=read("common/init/AMEntities.java")
items=read("common/init/AMItems.java")
event=read("common/handler/EventHandler.java")
layers=read("client/ClientInit.java")
sled=read("common/entity/EclipseAirSled.java")
sledItem=read("common/item/EclipseAirSledItem.java")
sledModel=read("client/model/EclipseAirSledModel.java")
broom=read("common/entity/EclipseMagicBroom.java")
broomItem=read("common/item/EclipseMagicBroomItem.java")
broomModel=read("client/model/EclipseMagicBroomModel.java")
slip=read("common/block/slipstream/EclipseSlipstreamGeneratorBlockEntity.java")
slipBlock=read("common/block/slipstream/EclipseSlipstreamGeneratorBlock.java")
blocks=read("common/init/AMBlocks.java")
blockEntities=read("common/init/AMBlockEntities.java")
soul=read("common/item/EclipseGuardianSoulboundEvents.java")
def png(rel):
    return (assets/rel).read_bytes()[:8]==bytes((137,80,78,71,13,10,26,10))
def recipe(id):
    return json.loads((gen/"recipes"/(id+".json")).read_text(encoding="utf-8"))
def loot(id):
    return json.loads((gen/"loot_tables/entities"/(id+".json")).read_text(
        encoding="utf-8"))
airloot=loot("air_guardian")
rare=airloot["pools"][2] if len(airloot["pools"])>2 else {}
try:
 rareItem=rare["entries"][0]
except (IndexError,KeyError):
 rareItem={}
broomRecipe=recipe("magic_broom")
slipRecipe=recipe("slipstream_generator")
testfiles={
    "EclipseCP12TransportGameTests.java":8,
    "EclipseCP12NegativeGameTests.java":3
}
testCounts={
    name:(tests/name).read_text(encoding="utf-8").count("@GameTest(")
    for name in testfiles
}
checks={
 "two_unique_original_entitytypes":
    all(len(re.findall(r'ENTITY_TYPES\.register\(\s*"'+x+r'"',entities))==1
        for x in ("air_sled","magic_broom")),
 "two_unique_real_itemtypes":
    all(len(re.findall(r'ITEMS\.register\(\s*"'+x+r'"',items))==1
        for x in ("air_sled","magic_broom")),
 "real_living_mob_attributes":
    all("event.put(AMEntities."+name+".get()" in event
        for name in ("AIR_SLED","MAGIC_BROOM")),
 "both_client_3d_renderers_and_layers":
    all("event.registerEntityRenderer(AMEntities."+name+".get()" in layers
        for name in ("AIR_SLED","MAGIC_BROOM"))
    and all("Eclipse"+t+"Model.LAYER_LOCATION" in layers
            for t in ("AirSled","MagicBroom"))
    and "CubeListBuilder.create().texOffs(21,0)" in sledModel
    and "CubeListBuilder.create().texOffs(0,9)" in broomModel,
 "original_air_guardian_png_used":
    png("textures/entity/air_guardian.png")
    and "textures/entity/air_guardian.png" in
        read("client/renderer/entity/EclipseAirSledRenderer.java"),
 "real_original_magic_broom_png":
    png("textures/entity/magic_broom.png")
    and "textures/entity/magic_broom.png" in
        read("client/renderer/entity/EclipseMagicBroomRenderer.java"),
 "client_item_icons_do_not_have_missing_texture":
    all(png("textures/item/"+id+".png")
        and (assets/"models/item"/(id+".json")).exists()
        for id in ("air_sled","magic_broom")),
 "air_sled_is_really_rider_controlled":
    "getControllingPassenger()" in sled
    and "player.zza" in sled and "player.xxa" in sled
    and "Vec3.directionFromRotation" in sled
    and "move(MoverType.SELF,velocity)" in sled
    and "getPassengersRidingOffset(){return 1.45d;}" in sled,
 "air_sled_is_original_undeathbreakable_and_soulbound":
    "public boolean hurt(net.minecraft.world.damagesource.DamageSource source" in sled
    and "return false;" in sled
    and "isOriginalSoulbound=true;" in sled
    and "cp11Soulbound" in sled
    and "level.addFreshEntity(sled)" in sledItem,
 "air_guardian_30percent_player_kill_soulbound_drop":
    rare.get("conditions",[])[0].get("condition")=="minecraft:killed_by_player"
    and rare.get("conditions",[])[1].get("chance")==0.3
    and rareItem.get("name")=="arsmagicalegacy:air_sled"
    and any(fn.get("tag")=="{cp11Soulbound:1b}"
        for fn in rareItem.get("functions",[]))
    and "i==AMItems.AIR_SLED.get()" in soul,
 "broom_is_AUTOMATED_not_a_fake_rideable_vehicle":
    "extends PathfinderMob" in broom
    and "SLOT_COUNT=10" in broom
    and "public boolean collect(ItemEntity drop)" in broom
    and "public int depositOnce()" in broom
    and "getNavigation().moveTo(targetItem,.55d)" in broom
    and "startRiding(" not in broom,
 "broom_chest_position_owner_and_10slots_survive_reload":
    all(token in broom for token in ("cp12ChestPos","cp12Owner",
        "cp12BroomInventory","tag.getList(","SimpleContainer(SLOT_COUNT)")),
 "broom_no_dupe_lossless_partial_transfer":
    all(token in broom for token in (
        "ItemHandlerHelper.insertItem(inventory,stack.copy(),false)",
        "int delta=stack.getCount()-leftover.getCount()",
        "items.setItem(i,leftover)",
        "else drop.setItem(leftover)",
        "drop.getOwner()!=null")),
 "broom_stays_near_chest_and_no_chunkload":
    "MAX_CHEST_RANGE=16d" in broom
    and "server.hasChunkAt(chestPos)" in broom
    and "server.hasChunkAt(pos)" in broom
    and "chestPos.getX()+.5" in broom,
 "historical_broom_retrieval_with_existing_wrench_substitute":
    "player.getItemInHand(hand).is(AMItems.CRYSTAL_WRENCH.get())" in broom
    and "owner.equals(player.getUUID())" in broom
    and "spawnAtLocation(new ItemStack(AMItems.MAGIC_BROOM.get()))" in broom,
 "broom_item_must_actually_bind_to_existing_inventory":
    "EclipseMagicBroom.isValidChest(server,chest)" in broomItem
    and "broom.configureChest(chest,ctx.getPlayer().getUUID())" in broomItem
    and "server.addFreshEntity(broom)" in broomItem,
 "broom_exact_original_survival_recipe":
    broomRecipe["pattern"]==[" S ","ASA"," H "]
    and broomRecipe["key"]["A"]["item"]=="arsmagicalegacy:arcane_ash"
    and broomRecipe["key"]["H"]["item"]=="minecraft:hay_block",
 "real_slipstream_block_and_blockentity_registered":
    'BLOCKS.register("slipstream_generator"' in blocks
    and 'BLOCK_ENTITY_TYPES.register("slipstream_generator"' in blockEntities
    and 'ITEMS.register("slipstream_generator"' in items
    and (assets/"models/block/slipstream_generator.json").exists(),
 "real_slipstream_50_height_and_look_controls":
    "EFFECT_HEIGHT=50" in slip
    and "player.getXRot()" in slip
    and "player.isShiftKeyDown()" in slip
    and "ClipContext.Block.COLLIDER" in slip
    and "player.fallDistance=0f" in slip,
 "real_integer_etherium_consumption_and_save":
    "ETHERIUM_COST_PER_PLAYER_TICK=.25d" in slip
    and "EtheriumHelper.instance()" in slip
    and "getEtheriumProvider(server,supply).resolve()" in slip
    and "provider.consume(server,pos,debit)" in slip
    and "cp12SlipstreamFraction" in slip
    and "lift.setChanged()" in slip,
 "slipstream_original_specific_subtype_recipe":
    slipRecipe["pattern"]==["WWW","FAF","WWW"]
    and slipRecipe["key"]["W"]["item"]=="arsmagicalegacy:witchwood_log"
    and slipRecipe["key"]["A"]["type"]=="forge:partial_nbt"
    and "arsmagicalegacy:air" in slipRecipe["key"]["A"]["nbt"],
 "cp12_eleven_defined_java_gametests":
    testCounts==testfiles and sum(testCounts.values())==11,
 "version_222":"mod_version=1.5.0-restored.222" in
    (root/"gradle.properties").read_text(encoding="utf-8")
}
report={
 "checkpoint":"CP12 PARTIAL v2.22",
 "status":"SOURCE ONLY; NO confirmed Python execution, Forge build, GameTests or playable jar",
 "new_original_entitytypes":["air_sled","magic_broom"],
 "new_utility_block":"slipstream_generator",
 "original_source_files":[
    "Mithion/ArsMagica2 EntityAirSled ItemAirSled RenderAirSled ModelAirGuardianHoverball",
    "Mithion/ArsMagica2 EntityBroom ItemMagicBroom EntityAIPickup EntityAIChestDeposit EntityBroomInventory",
    "Mithion/ArsMagica2 TileEntitySlipstreamGenerator BlocksCommonProxy recipes"],
 "air_guardian_original_rare_sled_drop":0.30,
 "magic_broom_internal_slots":10,
 "slipstream_height_blocks":50,
 "slipstream_etherium_per_player_per_tick":0.25,
 "cp12_gametests_defined":sum(testCounts.values()),
 "cp12_gametests_executed":0,
 "forge_build_verified":False,
 "remaining_original_utilities":[
    "Everstone", "Seer Stone", "nine original Crystal Marker modes",
    "full Etherium network Slipstream link",
    "dimension transfer/portals and full MP riding physics",
    "historical custom GUI/texture/sounds (CP14)"
 ],
 "checks":checks
}
(root/"cp12_v222_source_evidence.json").write_text(
    json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
failed=[k for k,value in checks.items() if not value]
if failed:raise SystemExit("CP12 v2.22 SOURCE gate FAILED: "+", ".join(failed))
print("CP12 v2.22 static source gate passes IF run; 11 defined/unexecuted GameTests; no Forge build")
