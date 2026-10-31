#!/usr/bin/env python3
"""CP1 source audit: print restored crafting control and detect recipe defects.

This runs after v0.45 patches in CI and does not change Java code. It records
facts about the *merged* restoration, rather than mistaking upstream for it.
"""
from pathlib import Path
import json
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: v046_cp1_source_audit.py arsmagica-upstream")
root = Path(sys.argv[1])
src = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
altar_path = src / "common/block/altar/AltarCoreBlockEntity.java"
text = altar_path.read_text(encoding="utf-8")
lines = text.splitlines()
for keyword in ["public void load(", "public void saveAltar(", "void consumeTick()", "public Queue<ISpellIngredient> getRecipe()", "private void finishRecipe()"]:
    matching = [i for i, line in enumerate(lines) if keyword in line]
    if len(matching) != 1:
        raise RuntimeError(f"CP1 must resolve exactly one method: {keyword}, found {len(matching)}")
    start = matching[0]
    braces = 0
    end = None
    seen = False
    for i in range(start, len(lines)):
        braces += lines[i].count("{") - lines[i].count("}")
        if "{" in lines[i]:
            seen = True
        if seen and braces == 0:
            end = i + 1
            break
    if end is None:
        raise RuntimeError("CP1 invalid Java braces in " + keyword)
    print(f"\n=== CP1 MERGED-SOURCE: {keyword} [{start+1}:{end}] ===")
    print("\n".join(f"{i+1:4} {lines[i]}" for i in range(start, min(end, start+120))))
for key in ("eclipseRuneStarted", "eclipseBindingType", "eclipseCraftingBook", "SUMMON_TYPE_ALTA_KEY"):
    print("CP1 FIELD", key, "occurrences=", text.count(key))

recipes = root / "src/main/generated/data/arsmagicalegacy/spell_parts"
if not recipes.is_dir():
    raise RuntimeError("Missing generated spell parts recipe directory")
files = sorted(recipes.glob("*.json"))
if len(files) < 100:
    raise RuntimeError(f"Too few spell part data files: {len(files)}")
details = []
errors = []
noncraftable = []
for path in files:
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(d, dict) or not isinstance(d.get("recipe"), list):
            raise ValueError("missing recipe list")
        recipes_list = d["recipe"]
        if not recipes_list:
            # Original ScrambleSynapses returns Object[0]. Original Nauseate
            # requires unobtainable Blocks.END_PORTAL, so do not fabricate
            # a 1.20.1 Survival recipe. Both exceptions are noncraftable.
            if path.stem in ("scramble_synapses", "nausea"):
                noncraftable.append(path.stem)
            else:
                errors.append(f"{path.name}: unexpected empty recipe")
        for j, ingredient in enumerate(recipes_list):
            kind = ingredient.get("type", "")
            if not kind.startswith("arsmagicalegacy:"):
                errors.append(f"{path.name} step {j}: unknown type {kind}")
            if kind == "arsmagicalegacy:ingredient" and (ingredient.get("count", 0) <= 0 or "ingredient" not in ingredient):
                errors.append(f"{path.name} step {j}: invalid item ingredient")
            if kind == "arsmagicalegacy:etherium" and ingredient.get("amount", 0) <= 0:
                errors.append(f"{path.name} step {j}: invalid etherium amount")
        details.append({"part":path.stem,"steps":len(recipes_list),
                        "types":[x.get("type","?") for x in recipes_list]})
    except (ValueError, KeyError, TypeError) as exc:
        errors.append(f"{path.name}: {exc}")
# Every registered spell part must have actual data. This is a stronger
# requirement than merely counting JSON files: omissions would prevent a
# registered shape, modifier or component from being crafted in survival.
registrations_path = src / "common/init/AMSpellParts.java"
registrations_source = registrations_path.read_text(encoding="utf-8")
registered = set(re.findall(r'SPELL_PARTS\.register\("([^"]+)"', registrations_source))
provided = {path.stem for path in files}
missing = sorted(registered - provided)
extensions = sorted(provided - registered)
if len(registered) < 100:
    raise RuntimeError("CP1 spell parts registry unexpectedly small")
if missing:
    errors.extend(f"Registered spell part missing recipe: {name}" for name in missing)
report = {"part_count":len(files), "registered_part_count":len(registered),
          "registered_without_data":missing, "additional_data_parts":extensions,
          "parts":details,"noncraftable_original_parts":noncraftable,"errors":errors}
output = root / "cp1_recipe_inventory.json"
output.write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n",encoding="utf-8")
print("CP1 RECIPE INVENTORY:",len(files),"data files,",len(registered),
      "registered parts, missing=",len(missing),"known noncraftable=",noncraftable,
      "problems=",len(errors))
for error in errors[:30]:
    print("CP1 RECIPE PROBLEM",error)
# Empty recipe is legitimate for noncraftable components; inventory report
# captures it for followup rather than failing the whole mod immediately.
if errors:
    raise RuntimeError("CP1 invalid generated recipe data")
