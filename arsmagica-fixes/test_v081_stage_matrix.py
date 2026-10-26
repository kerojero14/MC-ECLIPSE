#!/usr/bin/env python3
"""Validates 119-class original recipe stage matrix, not a fake completed percentage."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v081_stage_matrix.py arsmagica-upstream")
r=json.loads((Path(sys.argv[1])/"cp3_v081_original_119_stage_matrix.json").read_text())
assert r["classes"]==119 and r["originalNonemptyRecipes"]==116
assert len(r["entries"])==119 and sum(r["totals"].values())==119
assert r["stageCountMatchesAreNotFullRecipeOrSurvivalParity"] is True
assert sum(e["category"]=="component" for e in r["entries"])==79
assert sum(e["category"]=="shape" for e in r["entries"])==19
assert sum(e["category"]=="modifier" for e in r["entries"])==21
print("PASS CP3 exact 119-class stage count audit with explicit unimplemented/mismatched outcomes")
