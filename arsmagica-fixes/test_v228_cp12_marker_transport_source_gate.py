#!/usr/bin/env python3
"""CP12 v2.28 REAL-TARGET source gate. Does not run Gradle/Forge.
Checks source shape, machine linkage, original-mode control and 25
defined Java GameTest annotations, not test execution.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v228_cp12_marker_transport_source_gate.py upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
def source(name):return (java/name).read_text(encoding="utf-8")
transport=source("common/block/crystal/EclipseCrystalMarkerTransport.java")
marker=source("common/block/crystal/EclipseCrystalMarkerBlockEntity.java")
habitat=source("common/block/flicker/FlickerHabitatBlockEntity.java")
gamefiles={
 "EclipseCP12TransportGameTests.java":8,
 "EclipseCP12NegativeGameTests.java":3,
 "EclipseCP12EverstoneGameTests.java":5,
 "EclipseCP12CrystalMarkerGameTests.java":4,
 "EclipseCP12MarkerTransportGameTests.java":5
}
counts={name:(tests/name).read_text(encoding="utf-8").count("@GameTest(")
        for name in gamefiles}
checks={
 "25_CP12_forge_gametests_defined":counts==gamefiles and sum(counts.values())==25,
 "not_wildcard_blank_filter":"if(!hasFilters())return false;" in marker,
 "all_4_historical_input_modes":all(t in transport for t in (
     "case 0 -> true","case 5 -> marker.filterHasItem(stack)",
     "case 6 -> marker.filterHasItem(stack)",
     "case 8 -> !marker.filterHasItem(stack)")),
 "all_7_historical_output_modes":all(t in transport for t in (
     "case 1,7 -> true","case 2 -> destinationCount>0",
     "case 3 -> marker.filterHasItem(stack)","case 4,5,8 ->")),
 "original_item_operation_cost":'originalOperationCost(0)' in transport and
    'EtheriumNetwork.take(server,habitat,fee)==fee' in transport,
 "bounded_loaded_chunks_no_teleport_duplication":
     all(t in transport for t in (
         "MAX_MARKERS=128","MAX_SLOTS_PER_INVENTORY=54",
         "server.hasChunkAt(probe)","server.getChunk(cx,cz,ChunkStatus.FULL,false)",
         "marker.habitatPos()","server.hasChunkAt(pos)")),
 "loaded_sided_Forge_inventory":
     "getCapability(ForgeCapabilities.ITEM_HANDLER,face.getOpposite())" in transport,
 "destination_never_source":
     'source.position.equals(target.position)' in transport and
     'source.inventory==target.inventory' in transport,
 "no_unchecked_item_destruction":
     all(t in transport for t in (
         "extractItem(srcSlot,1,true)","insertItem(dstSlot,proposed,true)",
         "if(!energy.getAsBoolean())","restore(source,srcSlot,taken,level,origin)",
         "Block.popResource(level,origin,remainder)")),
 "CP6_focus_and_timing_preserved":
     "if(active==0 && level instanceof net.minecraft.server.level.ServerLevel server" in habitat and
     habitat.count("EclipseCrystalMarkerTransport")==1 and
     "if(delay==Integer.MAX_VALUE || level.getGameTime()%delay!=0)return;" in habitat,
 "final_destination_fallback":"m.type()==7?11:m.priority()" in transport,
 "CP12_version_228":"mod_version=1.5.0-restored.228" in
                   (root/"gradle.properties").read_text(encoding="utf-8")
}
report={
 "checkpoint":"CP12 PARTIAL v2.28",
 "status":"PATCH STAGED ONLY; NO FORGE COMPILE / GAME TESTSERVER / SURVIVAL",
 "cp12_forge_tests_defined":25,
 "cp12_forge_tests_executed":0,
 "new_mechanics":"Crystal Marker real single-item transfer through linked CP6 Flicker Habitat",
 "original_1_10_2_rules":"0/5/6/8 source modes, 1/2/3/4/5/7/8 destination modes",
 "remaining":["Spell Export auto-updated altar filter and GUI",
              "markers' original Survival tier recipes",
              "end-to-end in-world powered transport tests",
              "full Slipstream CP4 Etherium network link",
              "Everstone facade render and original repair config",
              "dimension transfer fidelity, real Forge and two-player survival"],
 "checks":checks
}
(root/"cp12_v228_source_evidence.json").write_text(
 json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
if not all(checks.values()):
 raise SystemExit("CP12 v2.28 SOURCE gate FAILED: "+", ".join(k for k,v in checks.items() if not v))
print("CP12 source gate verified IF run: 25 definitions, zero Forge GameTests executed.")
