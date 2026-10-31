#!/usr/bin/env python3
"""CP12 v2.29 source gate. This file is NOT a Forge/Gradle test runner."""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v229_cp12_arcane_batch_source_gate.py upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
source=(java/"common/block/crystal/EclipseCrystalMarkerTransport.java").read_text()
counts={
 "EclipseCP12TransportGameTests.java":8,
 "EclipseCP12NegativeGameTests.java":3,
 "EclipseCP12EverstoneGameTests.java":5,
 "EclipseCP12CrystalMarkerGameTests.java":4,
 "EclipseCP12MarkerTransportGameTests.java":5,
 "EclipseCP12MarkerBatchGameTests.java":3
}
actual={filename:(tests/filename).read_text().count("@GameTest(")
        for filename in counts}
checks={
 "arcane_32_upgrades":"if(\"arcane\".equals(affinity))arcane++" in source
                    and "arcane*32" in source and "Math.max(1" in source,
 "uses_CP6_affinities":"controller.getNeighborUpgradeAffinities()" in source,
 "batch_supported":"transferBatch(IItemHandler source" in source,
 "limit_regulate_input":'input.getFilterCount(proposal)' in source,
 "limit_regulate_output":'output.getFilterCount(proposal)-already' in source,
 "charge_only_once":"EtheriumNetwork.take(server,habitat,fee)==fee" in source
                    and source.count("EtheriumNetwork.take(server,habitat,fee)")==1,
 "source_restoration":"restore(source,srcSlot,taken,level,origin)" in source
                      and "restore(source,srcSlot,remainder,level,origin)" in source,
 "first_simulation":"extractItem(srcSlot,Math.min(amount,192),true)" in source,
 "not_fake_test_run":actual==counts and sum(actual.values())==28,
 "version_229":"mod_version=1.5.0-restored.229" in
               (root/"gradle.properties").read_text()
}
(root/"cp12_v229_source_evidence.json").write_text(json.dumps({
 "checkpoint":"CP12 PARTIAL v2.29",
 "status":"SOURCE ONLY. 28 Java GameTest methods defined, zero executed.",
 "mechanic":"CP6 ARCANE affinity +32 item per operation, paid once",
 "checks":checks},indent=2)+"\n")
if not all(checks.values()):
 raise SystemExit("CP12 v2.29 source gate FAILED: "+", ".join(k for k,v in checks.items() if not v))
print("CP12 v2.29 static gate passed if run; no Forge compile or executed GameTests.")
