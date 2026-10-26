#!/usr/bin/env python3
"""Static CP4 v0.88 assertions for loaded-chunk routing and in-world UI."""
import json
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v088_cp4_relay_and_status.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/power"
path=(src/"EclipsePowerNodePathfinder.java").read_text(encoding="utf-8")
battery=(src/"EclipseManaBatteryBlock.java").read_text(encoding="utf-8")
conduit=(src/"EclipseEssenceConduitBlock.java").read_text(encoding="utf-8")
be=(src/"EclipseManaBatteryBlockEntity.java").read_text(encoding="utf-8")
for marker in (
    "ChunkAccess chunk=level.getChunk(chunkX,chunkZ,ChunkStatus.FULL,false)",
    "chunk.getBlockEntitiesPos()",
    "level.hasChunkAt(probe)",
    "MAX_EXAMINED_BLOCK_ENTITIES=8192",
    "MAX_RELAYS=96, MAX_HOPS=8",
    "level.hasNeighborSignal(possible)",
    "relay.mayRelay()",
    "level.isClientSide()",
):
    assert marker in path,marker
assert "BlockPos.betweenClosed(" not in path
assert "level.getChunk(chunkX,chunkZ)" not in path  # never load chunks implicitly
assert "getActiveEtheriumType()" in be
assert "message.arsmagicalegacy.mana_battery_status" in battery
assert "message.arsmagicalegacy.essence_conduit_status" in conduit
assert "if(!player.getItemInHand(hand).isEmpty())return InteractionResult.PASS;" in battery
assert "if(!player.getItemInHand(hand).isEmpty())return InteractionResult.PASS;" in conduit
for locale in ("en_us","de_de"):
    keys=json.loads((root/"src/main/resources/assets/arsmagicalegacy/lang"/
                     (locale+".json")).read_text(encoding="utf-8"))
    assert keys["message.arsmagicalegacy.mana_battery_status"].count("%s")==5,locale
    assert keys["message.arsmagicalegacy.essence_conduit_status"].count("%s")==2,locale
suite=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4RelayGameTests.java").read_text(encoding="utf-8")
assert suite.count('@GameTest(template="empty"')==2
assert "Blocks.REDSTONE_BLOCK" in suite
assert "h.setBlock(ADJACENT,Blocks.AIR)" in suite
assert "mod_version=1.5.0-restored.88" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS CP4 v0.88: chunk-block-entity-only routing, hard bounds, Redstone relay, two-player-safe server messages, two Forge GameTests")
