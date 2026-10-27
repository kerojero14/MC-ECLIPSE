#!/usr/bin/env python3
"""CP4 v0.95: actual 1.10.2 g/h square-distance rather than hop-only sort."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v095_cp4_weighted_astar.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/power"
path=(src/"EclipsePowerNodePathfinder.java").read_text()
battery=(src/"EclipseManaBatteryBlockEntity.java").read_text()
dispatch=(src/"EclipsePowerNodeRegistry.java").read_text()
for marker in ("record WeightedRoute(int relayHops,long squaredDistance)",
"weightedRoute(Level level,BlockPos source,BlockPos target)",
"PriorityQueue<WeightedHop>",
"long edge=current.pos().distSqr(candidate)",
"long lastEdge=current.pos().distSqr(target)",
"MAX_EXAMINED_BLOCK_ENTITIES",
"MAX_RELAYS","MAX_HOPS","ChunkStatus.FULL,false",
"level.hasChunkAt(probe)"):
    assert marker in path,marker
assert "level.getChunk(cx,cz,ChunkStatus.FULL,true)" not in path
assert "long squaredDistance" in battery
assert "EclipsePowerNodePathfinder.weightedRoute(level,source,worldPosition)" in battery
assert "Comparator.comparingLong(SourceCandidate::squaredDistance)" in battery
assert "long distance=candidates.get(start).squaredDistance();" in dispatch
assert "candidates.get(end).squaredDistance()==distance" in dispatch
suite=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4WeightedRouteGameTests.java").read_text()
assert suite.count('@GameTest(template="empty"')==3
assert "route.squaredDistance()!=1" in suite
assert "candidates.get(1).squaredDistance()!=9" in suite
assert "mod_version=1.5.0-restored.95" in (root/"gradle.properties").read_text()
print("PASS CP4 v0.95 weighted safe loaded-node route, 3 Forge GameTests and fair cost priority")
