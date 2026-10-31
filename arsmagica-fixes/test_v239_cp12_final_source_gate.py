#!/usr/bin/env python3
"""CP12 v2.39 final source-only acceptance gate.

FAIL CLOSED. Checks actual generated 1.20.1 source, all 15 actual
marker recipes, original 180 tick Everstone, CP4 routed Slipstream,
live Spell Export 600/100 and all 41 in-main GameTest Java methods.
NOT proof of Java compilation, GameTest execution or Minecraft play.
"""
from pathlib import Path
import json,sys,hashlib
if len(sys.argv)!=2:raise SystemExit("Usage: test_v239_cp12_final_source_gate.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
resources=root/"src/main/generated/data/arsmagicalegacy/recipes"
def src(name):return (base/name).read_text(encoding="utf-8")
marker=src("common/block/crystal/EclipseCrystalMarkerBlockEntity.java")
markerBlock=src("common/block/crystal/EclipseCrystalMarkerBlock.java")
transport=src("common/block/crystal/EclipseCrystalMarkerTransport.java")
slip=src("common/block/slipstream/EclipseSlipstreamGeneratorBlockEntity.java")
ever=src("common/block/everstone/EclipseEverstoneBlockEntity.java")
altar=src("common/block/altar/AltarCoreBlockEntity.java")
checks={}
checks["version_239"]="mod_version=1.5.0-restored.239" in (root/"gradle.properties").read_text()
checks["nine_marker_blockstates"]=len(json.loads(
 (root/"src/main/resources/assets/arsmagicalegacy/blockstates/crystal_marker.json")
 .read_text())["variants"])==54
checks["original_ghost_slot_no_dupe"]=all(x in src(
 "common/block/crystal/EclipseCrystalMarkerMenu.java") for x in (
 "mayPickup(Player player){return false;}","return ItemStack.EMPTY;",
 "marker.setGhostFilter(slotId,sample)"))
checks["9_marker_modes_and_15_recipes"]=True
for n in range(9):
 p=resources/("crystal_marker_"+str(n)+".json")
 if not p.is_file():checks["9_marker_modes_and_15_recipes"]=False;break
 data=json.loads(p.read_text(encoding="utf-8"))
 if data["result"]["nbt"]!="{cp12MarkerType:"+str(n)+"}":
  checks["9_marker_modes_and_15_recipes"]=False;break
for a in (2,3,4):
 for b in (2,3,4):
  if a==b:continue
  p=resources/("crystal_marker_"+str(a)+"_to_"+str(b)+".json")
  if not p.is_file():checks["9_marker_modes_and_15_recipes"]=False;break
  data=json.loads(p.read_text(encoding="utf-8"))
  if data["result"]["nbt"]!="{cp12MarkerType:"+str(b)+"}":
   checks["9_marker_modes_and_15_recipes"]=False;break
checks["original_180_repair"]=all(x in ever for x in (
 "RECONSTRUCT_TICKS=180","poweredFromRedstone","poweredFromEverstone",
 "NbtUtils.writeBlockState(facade)"))
checks["spell_export_600_100_real_altar"]=all(x in marker for x in (
 "SPELL_EXPORT_RESCAN=600","SPELL_EXPORT_UPDATE=100",
 "getCurrentIngredient()","cp12IsCrafting()","previewNextIngredient("))
checks["spell_export_altar_public_readonly"]="public boolean cp12IsCrafting()" in altar
checks["cp4_real_power_route"]=all(x in slip for x in (
 "POWER_SEARCH_RADIUS=96","weightedRoute(server,source,pos)",
 "server.hasChunkAt(probe)","ChunkStatus.FULL,false",
 "provider.consume(server,pos,debit)",
 "ETHERIUM_COST_PER_PLAYER_TICK=.25d"))
checks["marker_transport_arcane_and_rollback"]=all(x in transport for x in (
 "arcane*32","transferBatch(source.inventory",
 "EtheriumNetwork.take(server,habitat,fee)==fee",
 "restore(source,srcSlot,taken,level,origin)",
 "server.getChunk(cx,cz,ChunkStatus.FULL,false)"))
checks["marker_survival_blockstate_loot"]=(
 "minecraft:copy_state" in (root/"src/main/generated/data/arsmagicalegacy/loot_tables/blocks/crystal_marker.json")
 .read_text() and "getTagElement(\"BlockStateTag\")" in
 src("common/item/EclipseCrystalMarkerItem.java"))
assertions={
 "EclipseCP12TransportGameTests.java":8,
 "EclipseCP12NegativeGameTests.java":3,
 "EclipseCP12EverstoneGameTests.java":5,
 "EclipseCP12CrystalMarkerGameTests.java":4,
 "EclipseCP12MarkerTransportGameTests.java":5,
 "EclipseCP12MarkerBatchGameTests.java":3,
 "EclipseCP12MarkerGhostMenuGameTests.java":4,
 "EclipseCP12SpellExportGameTests.java":4,
 "EclipseCP12FinalNetworkRecipeGameTests.java":5
}
methods={}
for filename,count in assertions.items():
 p=base/"test"/filename
 if not p.is_file():
  methods[filename]=-1
 else:
  code=p.read_text(encoding="utf-8")
  methods[filename]=code.count("@GameTest(") if (
    '@GameTestHolder("arsmagicalegacy")' in code
    and "@PrefixGameTestTemplate(false)" in code) else -1
checks["41_server_discoverable_gametests"]=(methods==assertions and
 sum(methods.values())==41)
checks["no_CP12_duplicate_test_class"]=all(
 not (root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"/n).exists()
 for n in assertions)
report={
 "checkpoint":"CP12 SOURCE MILESTONE 1.5.0-restored.239",
 "notReleaseReady":True,
 "verifiedAt":"source gate execution time only",
 "checks":checks,
 "forgeBuildExecuted":False,
 "forgeGameTestsExecuted":0,
 "gameTestsDefined":41,
 "fullSurvivalAndMultiplayerApproval":False,
 "unverified":["ForgeGradle Java17 compile/reobf",
   "Forge runGameTestServer all CP12 and prior checkpoints",
   "physical 2-player Air Sled/GUI/broom/chunk save-reload",
   "Minecraft crash/performance/40-mod compatibility",
   "Everstone facade dynamically sampled block rendering (CP14)",
   "original sounds/particle/model parity (CP14)"],
}
path=root/"cp12_v239_final_source_evidence.json"
path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[name for name,okay in checks.items() if not okay]
if bad:
 raise SystemExit("CP12 FINAL SOURCE GATE FAILED: "+", ".join(bad))
print("PASS CP12 v2.39 source gate: 15 recipes, 9 modes, 41 discoverable GameTests.")
print("NOT RELEASE: zero Forge GameTests run; compile and multiplayer remain mandatory.")
