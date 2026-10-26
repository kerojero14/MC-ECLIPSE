#!/usr/bin/env python3
"""No inflated percentages: verify numerator, denominator and report provenance."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v080_cp3_coverage.py arsmagica-upstream")
root=Path(sys.argv[1]);doc=json.loads((root/"cp3_v080_fidelity_evidence.json").read_text())
assert doc["historicalClassCount"]==119
assert doc["historicalNonemptyRecipeCount"]==116
assert len(doc["uniqueResourceNames"])==doc["uniqueOriginalSequencesExplicitlyOverlayAudited"]==101
assert doc["verifiedOriginalRecipeCoveragePercent"]==87.07
assert doc["remainingHistoricalSequencesWithoutIndividualBytecodeParityTest"]==15
assert doc["sourceSpellPartJsonCount"]>=doc["uniqueOriginalSequencesExplicitlyOverlayAudited"]
assert doc["registeredOrJsonCountIsNotBehaviorParity"] is True
print("PASS CP3 counts remain evidence-backed: 101/116 recipe parity, 15 unverified, no 100% claim")
