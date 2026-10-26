#!/usr/bin/env python3
"""Use the actual v0.36+ official Forge source, not pristine upstream guesses.

The v0.36 overlay already registered and implemented ALL formerly "missing"
CP2 spell parts. v0.75's separate EclipseOriginal classes would duplicate
registry ids and double-charge ManaLink. Keep existing source, verify exactly
one registration, retain existing source mechanics, then bump release version.
"""
import re,sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v076_cp2_layered_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
parts=(src/"common/init/AMSpellParts.java").read_text(encoding="utf-8")
base=src/"common/spell"
required={
  "components":{"mana_link":"ManaLink","mana_shield":"ManaShield",
                "accelerate":"Accelerate","freeze":"Freeze",
                "appropriation":"Appropriation"},
  "shapes":{"binding":"Binding","toggle":"Toggle"},
  "modifiers":{"radius":None,"speed":None},
}
errors=[]
for category,items in required.items():
    for name,cls in items.items():
        count=len(re.findall(r'SPELL_PARTS\.register\("'+re.escape(name)+r'"',parts))
        if count!=1: errors.append(f"{category}/{name} registry count {count} (required exactly one)")
        if cls is not None:
            file=src/("common/spell/"+("component" if category=="components" else "shape")+"/"+cls+".java")
            if not file.is_file():errors.append(f"{category}/{name} missing real source class {file}")
        p=root/("src/main/generated/data/arsmagicalegacy/spell_parts/"+name+".json")
        if not p.is_file():errors.append(f"{category}/{name} missing datapack entry")
        else:
            try:
                dat=json.loads(p.read_text(encoding="utf-8"))
                if not isinstance(dat.get("recipe"),list) or not dat.get("recipe"):
                    errors.append(f"{category}/{name} has no recipe")
            except ValueError:errors.append(f"{category}/{name} malformed JSON")
for name in ("mark","recall","jump_boost","temporal_anchor"):
    count=len(re.findall(r'SPELL_PARTS\.register\("'+name+r'"',parts))
    if count!=1: errors.append(f"{name} registry has {count} definitions, must have exactly one")
spell=(base/"Spell.java").read_text(encoding="utf-8")
for anchor in ("ManaLinkSupport.availableForCast(caster)",
               "ManaLinkSupport.spendFromLinks(serverPlayer, mana)",
               "EclipseSpellCastingGuard.validCost(mana)",
               "if (!level.isClientSide() && ManaLinkSupport.availableForCast(caster)"):
    if anchor not in spell:errors.append(f"Existing survival spell cost guard missing: {anchor}")
print("CP2 v0.36 layered spell-system gate:")
for cat,items in required.items():print(cat,list(items.keys()))
if errors:
    for e in errors:print("FAIL:",e,flush=True)
    raise RuntimeError("CP2 cannot compile with missing/doubled original registrations: "+str(len(errors))+" discrepancies")
properties=root/"gradle.properties"
data=properties.read_text(encoding="utf-8")
if data.count("mod_version=1.5.0-restored.74")!=1:
    raise RuntimeError("Unexpected prior restoration version before v0.76 layered gate")
properties.write_text(data.replace("mod_version=1.5.0-restored.74",
                                    "mod_version=1.5.0-restored.75"),encoding="utf-8")
print("PASS original 9 spell parts: one actual registration each, source classes and recipes; ManaLink old resource management reused")
