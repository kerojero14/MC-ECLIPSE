#!/usr/bin/env python3
"""CP6 v1.20 source/evidence gate for original Flicker creature, Jar, Lure,
Habitat timing, crafting and Forge GameTest definitions.

This gate checks applied Java sources; it does NOT simulate a forge runtime.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v120_cp6_real_flickers_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def read(path):return (src/path).read_text(encoding="utf-8")
aff=read("common/entity/flicker/EclipseFlickerAffinity.java")
entity=read("common/entity/flicker/EclipseFlickerEntity.java")
jar=read("common/item/EclipseFlickerJarItem.java")
lure=read("common/block/flicker/FlickerLureBlockEntity.java")
timing=read("common/block/flicker/EclipseFlickerTiming.java")
hab=read("common/block/flicker/FlickerHabitatBlockEntity.java")
block=read("common/block/flicker/FlickerBlock.java")
items=read("common/init/AMItems.java")
entities=read("common/init/AMEntities.java")
ev=read("common/handler/EventHandler.java")
client=read("client/ClientInit.java")
recipe=json.loads((root/"src/main/generated/data/arsmagicalegacy/recipes/flicker_jar.json").read_text(encoding="utf-8"))
testfile=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
tests={
    "historical_baseline":5,
    "habitat_base":4,
    "habitat_slot":4,
    "real_flicker":7,
    "operator_upgrade":5
}
checks={
 "10_registered_affinities":all('"'+name+'"' in aff for name in ["air","arcane","earth","ender","fire","ice","life","lightning","nature","water"]),
 "weighted_310":'TOTAL_WEIGHT=310' in aff and
     "WEIGHTS = {50,25,50,5,50,25,5,25,25,50}" in aff,
 "flicker_entity_registered":'ECLIPSE_FLICKER = ENTITY_TYPES.register("flicker"' in entities,
 "flicker_rendered":'AMEntities.ECLIPSE_FLICKER.get()' in client and
     "EclipseFlickerRenderer::new" in client,
 "flicker_attributes":'AMEntities.ECLIPSE_FLICKER.get()' in ev and
     "EclipseFlickerEntity.createAttributes()" in ev,
 "entity_persistent_synced_type":"SynchedEntityData" in entity and
     'tag.putString("flickerType"' in entity and 'tag.getString("flickerType")' in entity,
 "jar_registered":'ECLIPSE_FLICKER_JAR = ITEMS.register("flicker_jar"' in items,
 "jar_captured_on_server":"held.shrink(1)" in entity and "discard();" in entity and
     "getFlickerAffinity()" in entity and "isEmptyJar" in entity,
 "jar_no_invalid_affinities":"EclipseFlickerAffinity.valid" in jar and "ItemStack.EMPTY" in jar,
 "lure_5_percent_and_20":'level.random.nextFloat()<0.05F' in lure and
     'EtheriumNetwork.take(level,position,20)!=20' in lure,
 "lure_capture_every_200":'level.getGameTime()%200==0' in lure and
     'inflate(5)' in lure,
 "lure_real_forge_transaction":'extractItem(slot,1,true)' in lure and
     'extractItem(slot,1,false)' in lure and
     'ItemStack.isSameItemSameTags(preview,taken)' in lure and
     'inventory.insertItem(target,remaining,false)' in lure,
 "lure_loaded_bounded":'level.hasChunkAt(neighbor)' in lure and
     'Math.min(inventory.getSlots(),LIMIT)' in lure and "LIMIT=54" in lure,
 "lure_server_tick_registered":"FlickerLureBlockEntity.tick(world,pos,lureEntity)" in block,
 "filled_jar_in_habitat":'EclipseFlickerJarItem.affinity(stack)' in hab and
     'EclipseFlickerJarItem.affinity(held)' in block,
 "upgrade_accelerates":"EclipseFlickerTiming.interval(active,true" in hab and
     'getNeighborUpgradeAffinities()' in hab and
     '"lightning".equals(affinity)' in timing,
 "fishing_power_and_variable_interval":'active==6 && !level.hasNeighborSignal(pos)' in hab and
     'if (!level.hasNeighborSignal(origin))' in
       read("common/block/flicker/EclipseFlickerExtraOperators.java"),
 "original_jar_recipe":recipe["pattern"]==["NWN","G G"," G "] and
     recipe["key"]["W"]["item"]=="arsmagicalegacy:magic_wall" and
     recipe["key"]["G"]["item"]=="minecraft:glass_pane" and
     recipe["result"]["item"]=="arsmagicalegacy:flicker_jar",
 "version_v120":"mod_version=1.5.0-restored.120" in
     (root/"gradle.properties").read_text(encoding="utf-8"),
 "25_game_tests_defined":sum(
     (testfile/n).read_text(encoding="utf-8").count("@GameTest(")
     for n in ("EclipseCP6OriginalFlickerGameTests.java",
               "EclipseCP6BaseHabitatGameTests.java",
               "EclipseCP6HabitatSlotGameTests.java",
               "EclipseCP6RealFlickersGameTests.java",
               "EclipseCP6FlickerIntegrationGameTests.java"))==25
}
bad=[k for k,v in checks.items() if not v]
if bad:raise RuntimeError("CP6 v1.20 SOURCE FAIL: "+repr(bad))
report={
  "source_checks":checks,
  "source_checks_passed":sum(checks.values()),
  "game_tests_defined":25,
  "game_tests_executed":0,
  "forge_java17_compilation_confirmed":False,
  "flicker_lure_entity_jar_registered_in_source":True,
  "runtime_accepted":False,
  "visual_original_asset_parity":False,
  "full_cp6_completion":False,
}
(root/"cp6_v120_source_evidence.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(f"PASS CP6 v1.20: {len(checks)} checks on Java sources, 25 staged Forge GameTests, zero run; NO JAR")
