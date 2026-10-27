#!/usr/bin/env python3
"""Static audit of exact CP4 v0.90 graph algorithm and round-robin storage."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v090_cp4_path_priority.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/power"
path=(src/"EclipsePowerNodePathfinder.java").read_text(encoding="utf-8")
battery=(src/"EclipseManaBatteryBlockEntity.java").read_text(encoding="utf-8")
registry=(src/"EclipsePowerNodeRegistry.java").read_text(encoding="utf-8")
for term in ("int distanceInHops(","if(source.distSqr(destination)<=RADIUS_SQ)return 0;",
            "return current.depth+1;","return -1;","distanceInHops(level,source,destination)>=0",
            "MAX_EXAMINED_BLOCK_ENTITIES","ChunkStatus.FULL,false"):
    assert term in path,term
for term in ("record SourceCandidate(","getSourceCandidates()",
             "EclipsePowerNodePathfinder.distanceInHops(level,source,worldPosition)",
             "Comparator.comparingInt(SourceCandidate::relayHops)",
             "tag.putInt(CURSOR,sourceCursor);",
             "sourceCursor=Math.max(0,tag.getInt(CURSOR));",
             "advanceSourceCursor()"):
    assert term in battery,term
for term in ("getSourceCandidates()","java.util.Collections.rotate",
            "Math.floorMod(battery.getSourceCursor(),tier.size())",
            "if(total>0)battery.advanceSourceCursor();",
            "CHARGE_RATE-total","int distance=candidates.get(start).relayHops();"):
    assert term in registry,term
suite=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4PriorityGameTests.java").read_text(encoding="utf-8")
assert suite.count('@GameTest(template="empty"')==3
assert "a.getAmount()!=4000||b.getAmount()!=4000" in suite
assert "restored.getSourceCursor()!=1" in suite
assert "mod_version=1.5.0-restored.90" in (root/"gradle.properties").read_text()
print("PASS CP4 v0.90 source: loaded shortest path, stable fair route dispatch, NBT-serialized scheduling and 3 in-world tests")
