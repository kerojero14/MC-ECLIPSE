#!/usr/bin/env python3
"""CP2 original 1.10.2 class -> Forge 1.20.1 *mechanical* acceptance matrix.

Do not equate a JSON resource, language key, generic Effect adapter, or a
registered empty class with working original spell behavior.
"""
import json,re,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v074_cp2_semantic_matrix.py arsmagica-upstream")
root=Path(sys.argv[1])
manifest=json.loads((Path(__file__).parent/"ORIGINAL_AM2_1102_SPELL_PART_CLASSES.json").read_text())
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
registry=(src/"common/init/AMSpellParts.java").read_text(encoding="utf-8")
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
def snake(name):
    s=re.sub(r'(.)([A-Z][a-z]+)',r'\1_\2',name)
    s=re.sub(r'([a-z0-9])([A-Z])',r'\1_\2',s)
    return re.sub('_+','_',s).lower()
# Source backed equivalences are noted, NOT assumed to have gameplay parity.
renamed={
 "ao_e":"aoe","chrono_anchor":"temporal_anchor",
 "contingency_hit":"contingency_damage","drown":"drowning_damage",
 "slow":"slowness","slowfall":"slow_falling",
 "invisiblity":"invisibility","colour":"color",
 "target_non_solid_blocks":"target_non_solid",
 "velocity_added":"velocity","feather_touch":"silk_touch",
 "leap":"jump_boost","nauseate":"nausea","blind":"blindness",
 "harvest_plants":"harvest","buff_power":"effect_power",
 "contingency_death":"contingency_death",
 "contingency_fall":"contingency_fall",
 "contingency_fire":"contingency_fire",
 "contingency_health":"contingency_health",
}
# Hardcoded exclusions only for *historical* non-executable sentinels:
sentinels={"MissingShape","MissingModifier"}
# v0.73 and 0.74 are known source implementations, but not yet fully tested.
source_checked={"Mark","Leap","ChronoAnchor","RandomTeleport","Recall"}
report={"original_jar_sha256":manifest["sha256"],"items":[],"totals":{}}
registered={}
for match in re.finditer(r'RegistryObject<([^>]+)>\s+(\w+)\s*=\s*SPELL_PARTS\.register\("([^"]+)"\s*,\s*(.+?)\);',registry):
    clazz,constant,key,provider=match.groups()
    registered[key]={"java_type":clazz,"field":constant,"provider":provider}
for group in ("components","shapes","modifiers"):
    statuses={}
    for old in manifest[group]:
        key=snake(old)
        port=renamed.get(key,key)
        data_path=folder/(port+".json")
        reg=registered.get(port)
        data=None
        if data_path.exists():
            try: data=json.loads(data_path.read_text(encoding="utf-8"))
            except (ValueError,UnicodeError): pass
        craftable=isinstance(data,dict) and isinstance(data.get("recipe"),list) and len(data["recipe"])>0
        if old in sentinels: status="intentional_historical_placeholder"
        elif reg is None: status="missing_registered_part"
        elif data is None: status="missing_or_invalid_data"
        elif not craftable: status="noncraftable_or_missing_recipe"
        elif reg["java_type"] in ("Effect","GenericSpellModifier","Damage"):
            status="generic_adapter_semantics_unverified"
        elif old in source_checked:
            status="source_implementation_tests_pending"
        else: status="specific_implementation_semantics_unverified"
        statuses[status]=statuses.get(status,0)+1
        report["items"].append({
            "historical_class":f"am2.spell.{group[:-1] if group!='shapes' else 'shape'}.{old}",
            "group":group,"original_name":old,"ported_registry_id":port,
            "registry_present":reg is not None,
            "java_type":reg["java_type"] if reg else None,
            "resource_present":data is not None,
            "recipe_steps":len(data["recipe"]) if isinstance(data,dict)
                         and isinstance(data.get("recipe"),list) else None,
            "status":status,
            "behaviour_tested_in_client":False,
            "behaviour_tested_in_multiplayer":False,
        })
    report["totals"][group]=statuses
assert len(report["items"])==119
out=root/"cp2_original_119_semantic_matrix.json"
out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print("CP2 semantic evidence from real installed source:")
for group,counts in report["totals"].items():
    print(group,counts)
print("PENDING / MISSING:",", ".join(x["original_name"] for x in report["items"]
    if x["status"].startswith("missing_")))
print("Do not close CP2 until positive/negative behavior tests and multiplayer complete.")
