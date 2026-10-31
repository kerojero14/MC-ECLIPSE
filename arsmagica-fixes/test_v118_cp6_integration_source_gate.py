#!/usr/bin/env python3
"""CP6 v1.18 static integration gate.

Verifies applied Java sources, actual original PNG hashes, recipe,
registry/menu/habitat/jar/lure wiring and 21 defined Forge GameTest methods.
This DOES NOT compile Java or execute any Forge GameTests.
"""
from pathlib import Path
import hashlib
import json
import sys
if len(sys.argv)!=2:raise SystemExit(
    "Usage: test_v118_cp6_integration_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def read(rel):return (base/rel).read_text(encoding="utf-8")
jar=read("common/item/EclipseFlickerJarItem.java")
entity=read("common/entity/EclipseFlickerEntity.java")
lure=read("common/block/flicker/FlickerLureBlockEntity.java")
hab=read("common/block/flicker/FlickerHabitatBlockEntity.java")
block=read("common/block/flicker/FlickerBlock.java")
menu=read("common/block/flicker/EclipseFlickerHabitatMenu.java")
screen=read("client/gui/EclipseFlickerHabitatScreen.java")
timing=read("common/block/flicker/EclipseFlickerTiming.java")
creative=read("common/init/EclipseOriginalCreativeVisibility.java")
client=read("client/EclipseFlickerHabitatClientRegistration.java")
models=root/"src/main/resources/assets/arsmagicalegacy/models/item"
item_model=json.loads((models/"flicker_jar.json").read_text(encoding="utf-8"))
filled_model=json.loads((models/"flicker_jar_filled.json").read_text(encoding="utf-8"))
recipe=json.loads((root/"src/main/generated/data/arsmagicalegacy/recipes/flicker_jar.json").read_text(encoding="utf-8"))
assets={
 "textures/gui/flicker_habitat.png":"83d584da445ca9b0a5d63cf642579f2427da30f9dbfb84d58616915706a90c6c",
 "textures/item/flicker_jar.png":"652539917e5ea066f7a6eb49e9773b196ce17df8530d11e0fd5d78ad4e1ebdbb",
 "textures/item/flicker_jar_captured_overlay.png":"e9198bed1d34938cbe03faf19aa25c2eed77a085f9215d22e91ea6a8eb895653"}
resource=root/"src/main/resources/assets/arsmagicalegacy"
counts={}
for name in ("EclipseCP6OriginalFlickerGameTests.java",
             "EclipseCP6BaseHabitatGameTests.java",
             "EclipseCP6JarHabitatGameTests.java",
             "EclipseCP6TimingGameTests.java"):
    p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"/name
    txt=p.read_text(encoding="utf-8")
    counts[name]=txt.count("@GameTest(")
expected=(5,4,7,5)
checks={
  "jar_registry":"FLICKER_JAR = ITEMS.register" in read("common/init/AMItems.java"),
  "flicker_entity_registered":"ECLIPSE_FLICKER = ENTITY_TYPES.register" in read("common/init/AMEntities.java"),
  "flicker_attributes_registered":"event.put(AMEntities.ECLIPSE_FLICKER.get()" in read("common/entity/EclipseFlickerAttributes.java"),
  "flicker_renderer_registered":"event.registerEntityRenderer(AMEntities.ECLIPSE_FLICKER.get()" in read("client/EclipseFlickerRenderRegistration.java"),
  "menu_type_registered":"ECLIPSE_FLICKER_HABITAT = AMRegistries.MENU_TYPES.register" in read("common/init/AMMenuTypes.java"),
  "original_one_slot":"new net.minecraftforge.items.ItemStackHandler(1)" in hab and "getSlotLimit(int slot){return 1;}" in hab,
  "jar_or_focus_only":"EclipseFlickerJarItem" in hab and "FlickerFocusItem" in hab,
  "control_nbt":"control.serializeNBT()" in hab and "control.deserializeNBT" in hab,
  "control_cap_invalidation":"controlCap.invalidate()" in hab and "reviveCaps()" in hab,
  "operate_only_with_real_focus":"!block.hasInstalledFocus()" in hab,
  "jar_nbt_affinity":"eclipse_flicker_affinity" in jar and "validAffinity" in jar,
  "no_jar_rewrite":"isFilled(jar)" in jar and "return false" in jar,
  "lure_redstone":"level.hasNeighborSignal(pos)" in lure,
  "lure_five_percent":"level.random.nextFloat()>=.05f" in lure,
  "lure_spends_twenty":"EtheriumNetwork.take(level,pos,20)!=20" in lure,
  "weighted_historical_affinities":"int[] WEIGHTS={50,25,50,5,50,25,5,25,25,50}" in lure and "nextInt(310)" in lure,
  "capture_real_jar":"inventory.extractItem(slot,1,false)" in lure and "ItemStack.isSameItemSameTags(sample,taken)" in lure,
  "capture_real_entity":"flicker.discard()" in lure and "getEntitiesOfClass(EclipseFlickerEntity.class" in lure,
  "capture_rollback":"returnJar(inventory,slot,taken,level,pos)" in lure,
  "manual_entity_catch":"mobInteract(Player player,InteractionHand hand)" in entity and "EclipseFlickerJarItem.fill" in entity,
  "one_slot_forge_menu":"new SlotItemHandler(itemHandler,0,79,47)" in menu and "quickMoveStack" in menu and "stillValid" in menu,
  "server_open_menu":"NetworkHooks.openScreen" in block and "SimpleMenuProvider" in block,
  "original_screen_image":"textures/gui/flicker_habitat.png" in screen,
  "client_renderer_setup":"MenuScreens.register(" in client and "ItemProperties.register(" in client,
  "creative_items":"event.accept(AMItems.FLICKER_JAR)" in creative and "event.accept(AMItems.FLICKER_LURE)" in creative,
  "filled_empty_item_models":len(item_model.get("overrides",[]))==1 and
      "layer1" in filled_model.get("textures",{}),
  "historic_jar_pattern":recipe.get("pattern")==["NWN","G G"," G "] and
      recipe.get("result",{}).get("item")=="arsmagicalegacy:flicker_jar",
  "thirteen_timing_cases":all(f"case {i} " in timing or f"case {i}," in timing or (i==4 and "case 2,4 ->" in timing) for i in range(13)),
  "adjacent_lightning":"getLightningUpgradeCount()" in hab and "adjacentUpgradeAffinities()" in hab,
  "not_global_forty_tick":"level.getGameTime() % 40" not in hab,
  "exact_image_hashes":all(hashlib.sha256((resource/filename).read_bytes()).hexdigest()==sha
      for filename,sha in assets.items()),
  "total_21_inworld_tests":tuple(counts.values())==expected,
  "expected_version":"mod_version=1.5.0-restored.118"
      in (root/"gradle.properties").read_text(encoding="utf-8"),
}
failed=[name for name,ok in checks.items() if not ok]
if failed:raise RuntimeError("CP6 v1.18 gate FAILED: "+", ".join(failed))
evidence={"source_checks":checks,"defined_game_tests":counts,
          "total_game_tests_defined":sum(counts.values()),
          "forge_compilation_confirmed":False,"forge_game_tests_executed":0,
          "full_survival_multiplayer_acceptance":False,
          "historical_3d_flicker_model_restored":False}
(root/"cp6_v118_source_evidence.json").write_text(
    json.dumps(evidence,indent=2)+"\n",encoding="utf-8")
print(f"PASS CP6 v1.18: {len(checks)} source gates, {sum(counts.values())} Forge GameTests defined but not executed")
