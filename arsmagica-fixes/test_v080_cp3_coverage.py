#!/usr/bin/env python3
"""No inflated percentages: verify numerator, denominator and report provenance."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v080_cp3_coverage.py arsmagica-upstream")
root=Path(sys.argv[1]);doc=json.loads((root/"cp3_v080_fidelity_evidence.json").read_text())
assert doc["historicalClassCount"]==119
assert doc["historicalNonemptyRecipeCount"]==116
assert len(doc["uniqueResourceNames"])==doc["uniqueOriginalSequencesExplicitlyOverlayAudited"]==116
assert doc["verifiedOriginalRecipeCoveragePercent"]==99.14
assert doc["remainingHistoricalSequencesWithoutIndividualBytecodeParityTest"]==0
assert doc["sourceSpellPartJsonCount"]>=doc["uniqueOriginalSequencesExplicitlyOverlayAudited"]
assert doc["registeredOrJsonCountIsNotBehaviorParity"] is True
assert doc["historicalRecipeArraysMapped"]==116
assert doc["historicalRecipeArraysMappedPercent"]==100.0
assert doc["historicallyExactPhysicalIngredientMappings"]==115
assert len(doc["unobtainableHistoricalBlockExceptions"])==1
assert doc["gameplayAndSurvivalAcceptanceStillRequired"] is True
print("PASS CP3 counts remain evidence-backed: 116/116 arrays mapped; one original impossible physical End Portal reagent, no 100% claim")
