#!/usr/bin/env python3
"""CP2/3 source-backed audit of 119 original 1.10.2 AM2 spell-part classes.

The manifest was extracted from the user's exact original JAR. A matching JSON
means a port *resource exists*, NOT that behavior, mana, ingredients or GUI
are original-accurate. Output intentionally uses "present_unverified".
"""
import json
import re
import sys
from pathlib import Path

if len(sys.argv)!=2:
    raise SystemExit("Usage: audit_original_spell_parts_cp2_cp3.py arsmagica-upstream")
checkout=Path(sys.argv[1])
manifest=json.loads((Path(__file__).parent/"ORIGINAL_AM2_1102_SPELL_PART_CLASSES.json").read_text(encoding="utf-8"))
assert manifest["sha256"]=="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
assert tuple(len(manifest[k]) for k in ("components","shapes","modifiers"))==(79,19,21)
folder=checkout/"src/main/generated/data/arsmagicalegacy/spell_parts"
if not folder.is_dir():
    raise RuntimeError("Missing 1.20.1 generated spell-part JSON directory")

def snake(name):
    name=re.sub(r'(.)([A-Z][a-z]+)',r'\1_\2',name)
    name=re.sub(r'([a-z0-9])([A-Z])',r'\1_\2',name)
    return name.lower()

aliases={
    # Historical implementation typos and naming changes must be explicit,
    # not silently treated as complete behavior ports.
    "invisiblity":"invisibility",
    "colour":"color",
    "target_non_solid_blocks":"target_non_solid",
    "velocity_added":"velocity",
    "feather_touch":"silk_touch",
    "ao_e":"aoe",
    # Historical names whose modern implementations are explicitly renamed.
    "chrono_anchor":"temporal_anchor",
    "contingency_hit":"contingency_damage",
    "drown":"drowning_damage",
    "slow":"slowness",
    "slowfall":"slow_falling",
}
result={"original_sha256":manifest["sha256"],"category_summary":{},"classes":[]}
for group in ("components","shapes","modifiers"):
    counts={"present_unverified":0,"missing_json":0,"no_recipe":0,"invalid_json":0}
    for historical_class in manifest[group]:
        key=snake(historical_class)
        candidate_names=[key]
        if key in aliases:
            candidate_names.append(aliases[key])
        existing=[p for p in (folder/(n+".json") for n in candidate_names) if p.is_file()]
        if not existing:
            state="missing_json"; dest=None; recipe_steps=None
        else:
            file=existing[0];dest=file.relative_to(checkout).as_posix()
            try:
                obj=json.loads(file.read_text(encoding="utf-8"))
                recipe=obj.get("recipe")
                if not isinstance(recipe,list) or not recipe:
                    state="no_recipe";recipe_steps=0
                elif not all(isinstance(step,dict) and isinstance(step.get("type"),str) for step in recipe):
                    state="invalid_json";recipe_steps=len(recipe)
                else:
                    state="present_unverified";recipe_steps=len(recipe)
            except (ValueError,KeyError,TypeError):
                state="invalid_json";recipe_steps=None
        counts[state]+=1
        result["classes"].append({
            "group":group,"original":historical_class,
            "original_class":f"am2/spell/{'component' if group=='components' else 'shape' if group=='shapes' else 'modifier'}/{historical_class}.class",
            "port_name":key,"resource":dest,"recipe_steps":recipe_steps,
            "status":state,
        })
    result["category_summary"][group]=counts

report=checkout/"cp2_cp3_original_spell_part_coverage.json"
report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
for group,counts in result["category_summary"].items():
    print(f"CP2/3 {group}: {json.dumps(counts,sort_keys=True)}")
missing=[f"{i['group']}:{i['original']}({i['status']})"
         for i in result["classes"] if i["status"]!="present_unverified"]
print("CP2/3 UNVERIFIED/MISSING:", ", ".join(missing) if missing else "all JSON entries present; behavior STILL unverified")
print("Report:",report)
