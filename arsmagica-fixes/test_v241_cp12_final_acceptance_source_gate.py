#!/usr/bin/env python3
"""CP12 v2.41 FINAL source gate. Fail closed; never forge test status.

CP12 roadmap systems: rideable Air Sled; autonomous Magic Broom;
Slipstream with real CP4 routing; Crystal Markers all 9 type recipes and
ghost-slot automation; Everstone with historic 180 tick default; Astral
Barrier with original radius, 4 slots/teleport protection, powered
0.35 per radius per tick; prior CP8 Seer Stone, CP10 Inert Spawner,
CP7 Keystone/portal/dimension code are reused (not duplicated).

When invoked after the complete CP0-CP12 patch chain, validates source
and all 46 Forge GameTest declarations in the real main source set.
This is NOT equivalent to compiling/starting Forge.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v241_cp12_final_acceptance_source_gate.py upstream")
root=Path(sys.argv[1]);pkg="com/github/minecraftschurlimods/arsmagicalegacy"
main=root/"src/main/java"/pkg
resources=root/"src/main/generated/data/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
def read(rel):return (main/rel).read_text(encoding="utf-8")
barrier=read("common/block/astral/EclipseAstralBarrierBlockEntity.java")
guards=read("common/block/astral/EclipseAstralBarrierTeleportEvents.java")
barrierblock=read("common/block/astral/EclipseAstralBarrierBlock.java")
menu=read("common/block/astral/EclipseAstralBarrierMenu.java")
slipstream=read("common/block/slipstream/EclipseSlipstreamGeneratorBlockEntity.java")
everstone=read("common/block/everstone/EclipseEverstoneBlockEntity.java")
marker=read("common/block/crystal/EclipseCrystalMarkerBlockEntity.java")
transport=read("common/block/crystal/EclipseCrystalMarkerTransport.java")
testcases={
 "EclipseCP12TransportGameTests.java":8,
 "EclipseCP12NegativeGameTests.java":3,
 "EclipseCP12EverstoneGameTests.java":5,
 "EclipseCP12CrystalMarkerGameTests.java":4,
 "EclipseCP12MarkerTransportGameTests.java":5,
 "EclipseCP12MarkerBatchGameTests.java":3,
 "EclipseCP12MarkerGhostMenuGameTests.java":4,
 "EclipseCP12SpellExportGameTests.java":4,
 "EclipseCP12FinalNetworkRecipeGameTests.java":5,
 "EclipseCP12AstralBarrierGameTests.java":5
}
actual={}
for filename in testcases:
 p=main/"test"/filename
 actual[filename]=p.read_text(encoding="utf-8").count("@GameTest(") if p.is_file() else -1
checks={
 "version241":"mod_version=1.5.0-restored.241" in
              (root/"gradle.properties").read_text(encoding="utf-8"),
 "46_forge_main_game_test_methods":actual==testcases and sum(actual.values())==46,
 "no_CP12_test_source_shadowing":all(not
     (root/"src/test/java"/pkg/"test"/name).exists() for name in testcases),
 "exactly_one_astral_registration":(
   read("common/init/AMBlocks.java").count('BLOCKS.register("astral_barrier"')==1
   and read("common/init/AMItems.java").count('ITEMS.register("astral_barrier"')==1
   and read("common/init/AMBlockEntities.java").count(
       'BLOCK_ENTITY_TYPES.register("astral_barrier"')==1),
 "real_astral_paid_redstone_and_focus":all(x in barrier for x in (
     "ETHERIUM_PER_RADIUS_TICK=.35d",
     "BLOCK_DAMAGE_COST=50","BLOCK_MAGIC_DAMAGE=5f",
     "radius()>0","server.hasNeighborSignal(pos)",
     "provider.consume(server,worldPosition,units)==units",
     "lastPowerScan","weightedRoute(")),
 "astral_runes_and_gui_ghosts":all(x in barrier for x in (
     "EclipseKeystoneAccess.code(slots,1)",
     "ItemStackHandler(4)","setGhostRune(")) and
     "mayPickup(Player player){return false;}" in menu and
     "return ItemStack.EMPTY;" in menu and
     'ECLIPSE_ASTRAL_BARRIER' in read("common/init/AMMenuTypes.java"),
 "protected_original_ender_target":all(x in guards for x in (
     "EnderTeleportEvent","event.setCanceled(true);","be.damageBlockedTeleport(entity)",
     "EclipseKeystoneAccess.authorized(player,barrier.runeCode())")),
 "asrtal_survival_recipe":json.loads(
     (resources/"recipes/astral_barrier.json").read_text(encoding="utf-8"))
     ["pattern"]==["WVW","E E","WVW"],
 "astral_visual_placeholder_documented":
     (assets/"blockstates/astral_barrier.json").exists() and
     (assets/"models/item/astral_barrier.json").exists(),
 "slipstream_network_not_adjacent_only":all(x in slipstream for x in (
     "POWER_SEARCH_RADIUS=96","weightedRoute(server,source,pos)",
     "provider.consume(server,pos,debit)",
     "ETHERIUM_COST_PER_PLAYER_TICK=.25d")),
 "original_everstone_180":"RECONSTRUCT_TICKS=180" in everstone,
 "marker_all_nine_subtypes":all((resources/"recipes"/
     ("crystal_marker_"+str(n)+".json")).is_file() for n in range(9)),
 "marker_six_conversion_recipes":all((resources/"recipes"/
     ("crystal_marker_"+str(a)+"_to_"+str(b)+".json")).is_file()
     for a in (2,3,4) for b in (2,3,4) if a!=b),
 "marker_spell_export_and_paid_transport":all(x in marker for x in (
     "SPELL_EXPORT_RESCAN=600","SPELL_EXPORT_UPDATE=100",
     "cp12IsCrafting()")) and
     all(x in transport for x in (
     "arcane*32","EtheriumNetwork.take(server,habitat,fee)==fee",
     "restore(source,srcSlot,taken,level,origin)")),
 "prior_SeerStone_reused_no_duplicate":
     read("common/init/AMBlocks.java").count('BLOCKS.register("seer_stone"')==1,
 "prior_InertSpawner_reused_no_duplicate":
     read("common/init/AMBlocks.java").count('BLOCKS.register("inert_spawner"')==1,
}
report={
 "checkpoint":"CP12 v2.41 SOURCE CANDIDATE",
 "status":"SOURCE ACCEPTANCE ONLY; NOT CP12 DONE",
 "checks":checks,
 "actualGameTestMethodsInForgeMain":actual,
 "gameTestMethodsDefined":46,
 "gameTestMethodsRun":0,
 "forgeGradleCompiled":False,
 "releaseJarVerified":False,
 "originalJarEverstoneDefault":180,
 "originalJarAstralBarrierRadiusPerFocusTier":5,
 "originalJarAstralBarrierEnergyPerRadiusTick":0.35,
 "originalJarAstralBarrierDamageEnergy":50,
 "originalJarAstralBarrierDamage":5,
 "unclosed":[
  "Complete Java17 ForgeGradle compilation and actual Forge runGameTestServer",
  "Multiplayer Air Sled/Inventory/teleport/dimension/2-client test",
  "Real survival recipe validation across all other checkpoints",
  "Astral Barrier and Everstone original GUI/3D particle fidelity (CP14)",
  "Compatibility, migration and release-JAR acceptance (CP15)"
 ]
}
(root/"cp12_v241_final_source_evidence.json").write_text(
  json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("CP12 v2.41 FINAL SOURCE GATE FAILED: "+", ".join(bad))
print("CP12 v2.41 source checked: 46 discoverable Forge GameTests.")
print("No game server or Forge compilation executed. CP12 cannot yet be marked DONE.")
