#!/usr/bin/env python3
"""CP12 v2.26 Crystal Marker source gate. This cannot run a Forge server."""
from pathlib import Path
import re,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v226_cp12_marker_source_gate.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
read=lambda p:(base/p).read_text(encoding="utf-8")
block=read("common/block/crystal/EclipseCrystalMarkerBlock.java")
be=read("common/block/crystal/EclipseCrystalMarkerBlockEntity.java")
item=read("common/item/EclipseCrystalMarkerItem.java")
link=read("common/block/crystal/EclipseCrystalMarkerLinkEvents.java")
variants=json.loads((assets/"blockstates/crystal_marker.json").read_text(encoding="utf-8"))["variants"]
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12CrystalMarkerGameTests.java").read_text()
checks={
 "single_marker_block_id":read("common/init/AMBlocks.java").count('BLOCKS.register("crystal_marker"')==1,
 "single_marker_item_id":read("common/init/AMItems.java").count('ITEMS.register("crystal_marker"')==1,
 "single_marker_be":read("common/init/AMBlockEntities.java").count('BLOCK_ENTITY_TYPES.register("crystal_marker"')==1,
 "nine_original_mode_ids":all(str(n) in block for n in range(9)) and "IntegerProperty.create(\"type\",0,8)" in block,
 "all_54_mode_facing_json_states":len(variants)==54,
 "nine_creative_nbt_variants":"markerType<9;markerType++" in read("common/init/EclipseOriginalCreativeVisibility.java"),
 "sided_roles":all(x in block for x in (
     "type==0||type==5||type==6||type==8",
     "type==1||type==2||type==3||type==4")),
 "filter_count_and_priority":all(x in be for x in (
     "FILTER_SIZE=9","priority=(priority+1)%10","ItemStack.isSameItemSameTags",
     "getFilterCount(ItemStack stack)")),
 "nbt_habitat_and_filter":all(x in be for x in (
     'tag.put("filterItems",filters.serializeNBT())','tag.putInt("priority",priority)',
     'tag.putLong("habitatPos",habitatPos.asLong())')),
 "secure_habitat_range":all(x in be for x in (
     "MAX_HABITAT_DISTANCE_SQ=400d","server.hasChunkAt(target)",
     "FlickerHabitatBlockEntity")),
 "server_wrench_two_point_link":all(x in link for x in (
     "PlayerInteractEvent.RightClickBlock","getPersistentData()",
     "server","marker.linkHabitat(clicked)")) if False else
    all(x in link for x in (
     "PlayerInteractEvent.RightClickBlock","getPersistentData()",
     "ServerPlayer","marker.linkHabitat(clicked)")),
 "survival_type_drops":"getDrops(BlockState state," in block and
    "state.getValue(TYPE)" in block,
 "four_marker_gametests":tests.count("@GameTest(")==4,
 "twenty_total_cp12_tests":sum(
    (root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"/p).read_text().count("@GameTest(")
    for p in ["EclipseCP12TransportGameTests.java","EclipseCP12NegativeGameTests.java",
              "EclipseCP12EverstoneGameTests.java","EclipseCP12CrystalMarkerGameTests.java"])==20,
 "version_226":"mod_version=1.5.0-restored.226" in (root/"gradle.properties").read_text()
}
report={
 "checkpoint":"CP12 PARTIAL v2.26",
 "cp12_gametests_defined":20,
 "cp12_gametests_executed":0,
 "build_verified":False,
 "implemented_source":["Air Sled","Magic Broom","Slipstream","Everstone",
     "Seer Stone from CP8","Crystal Marker 9 type registrations, filter storage and Habitat links"],
 "remaining":["Crystal Marker 9 real Flicker operator flows (including Spell Export)",
     "Crystal Marker historic GUI and recipes","Everstone facade renderer and exact config timer",
     "full power relay network Slipstream","dimension transport parity",
     "actual Forge build/GameTests/2-player/restart survival"],
 "checks":checks
}
(root/"cp12_v226_source_evidence.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("CP12 v2.26 source gate FAILED: "+", ".join(bad))
print("CP12 v2.26 source gate passed if executed; 20 tests defined and zero executed.")
