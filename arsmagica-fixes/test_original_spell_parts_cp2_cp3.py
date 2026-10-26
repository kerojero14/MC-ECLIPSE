#!/usr/bin/env python3
"""Ensure original AM2 class inventory is immutable and audit output honest."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_original_spell_parts_cp2_cp3.py arsmagica-upstream")
root=Path(sys.argv[1])
manifest=json.loads((Path(__file__).parent/"ORIGINAL_AM2_1102_SPELL_PART_CLASSES.json").read_text())
out=json.loads((root/"cp2_cp3_original_spell_part_coverage.json").read_text())
assert [len(manifest[g]) for g in ("components","shapes","modifiers")]==[79,19,21]
for g in ("components","shapes","modifiers"):
    assert len(set(manifest[g]))==len(manifest[g])
assert len(out["classes"])==119
assert sum(sum(v.values()) for v in out["category_summary"].values())==119
assert set(i["status"] for i in out["classes"]) <= {"present_unverified","missing_json","no_recipe","invalid_json"}
for name in ("ChronoAnchor","Leap","Mark","ManaLink"):
    assert any(i["original"]==name and i["group"]=="components" for i in out["classes"])
assert out["original_sha256"]==manifest["sha256"]
print("PASS CP2/3 original 119-class inventory and transparent non-semantic JSON gap audit")
