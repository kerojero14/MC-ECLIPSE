#!/usr/bin/env python3
"""Enforce honesty and complete inventory in CP2 119-class matrix."""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: test_v074_cp2_semantic_matrix.py arsmagica-upstream")
root=Path(sys.argv[1])
report=json.loads((root/"cp2_original_119_semantic_matrix.json").read_text())
assert len(report["items"])==119
assert len({x["historical_class"] for x in report["items"]})==119
for item in report["items"]:
    assert item["behaviour_tested_in_client"] is False
    assert item["behaviour_tested_in_multiplayer"] is False
    assert item["status"] not in ("complete","done","original_parity_confirmed")
for old in ("Leap","ChronoAnchor","Mark","ManaLink","MissingShape","MissingModifier"):
    assert any(x["original_name"]==old for x in report["items"]),old
for name in ("MissingShape","MissingModifier"):
    assert next(x for x in report["items"] if x["original_name"]==name)["status"]=="intentional_historical_placeholder"
print("PASS CP2 original 119-class matrix, no invented 100% parity")
