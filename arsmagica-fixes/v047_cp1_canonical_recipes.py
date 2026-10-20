#!/usr/bin/env python3
"""CP1: restore original Ars Magica 2 altar recipes for 8 core spell parts.

Historical baseline: Mithion/ArsMagica2 (master) getRecipeItems() methods.
This modifies only recipe sequences, leaving modern mana costs, behavior,
affinity metadata, GUI resource IDs and 1.20.1 mod ID untouched.
Expected Forge spell-part JSON schema: arsmagicalegacy:ingredient/etherium.
"""
import json
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: v047_cp1_canonical_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
def item(name):
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":name}}
def tag(name):
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"tag":name}}
def essence(affinity):
    return {"type":"arsmagicalegacy:ingredient","count":1,
            "ingredient":{"type":"forge:nbt","count":1,
                          "item":"arsmagicalegacy:affinity_essence",
                          "nbt":json.dumps({"arsmagicalegacy:affinity":"arsmagicalegacy:"+affinity},
                                           separators=(",",":"))}}
def power(amount, types=("LIGHT","NEUTRAL","DARK")):
    return {"type":"arsmagicalegacy:etherium","amount":amount,"types":list(types)}

# Source references:
# shapes: Projectile.java, Rune.java, Channel.java, Zone.java
# components: Heal.java, Blink.java, Dig.java, Transplace.java
# Original arrays preserve EXACT ordering; equivalent Forge item tags are used
# for items which were metadata-based in Minecraft 1.7.10.
canonical = {
    "projectile":[tag("forge:dusts/vinteum"), item("minecraft:arrow"), item("minecraft:snowball")],
    "rune":[item("arsmagicalegacy:blue_rune"), item("arsmagicalegacy:red_rune"),
            item("arsmagicalegacy:white_rune"), item("arsmagicalegacy:black_rune"),
            item("arsmagicalegacy:orange_rune"), item("arsmagicalegacy:purple_rune"),
            item("arsmagicalegacy:yellow_rune")],
    "channel":[item("arsmagicalegacy:arcane_ash"), essence("arcane"),
               item("arsmagicalegacy:tarma_root"), power(500)],
    "zone":[item("arsmagicalegacy:tarma_root"),tag("forge:gems/moonstone"),
            tag("forge:gems/sunstone"),item("minecraft:diamond")],
    "heal":[item("arsmagicalegacy:green_rune"),item("arsmagicalegacy:aum")],
    "blink":[item("arsmagicalegacy:purple_rune"),item("minecraft:ender_pearl")],
    "dig":[item("arsmagicalegacy:orange_rune"),item("minecraft:iron_shovel"),
           item("minecraft:iron_pickaxe")],
    "transplace":[item("arsmagicalegacy:red_rune"),item("minecraft:compass"),
                  item("arsmagicalegacy:blue_rune"),item("minecraft:ender_pearl")]
}
report={}
for name,recipe in canonical.items():
    p=folder/(name+".json")
    data=json.loads(p.read_text(encoding="utf-8"))
    if not isinstance(data.get("recipe"),list):
        raise RuntimeError("Missing source recipe "+name)
    old=data["recipe"]
    data["recipe"]=recipe
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    report[name]={"old_steps":len(old),"original_steps":len(recipe),
                  "changed":old!=recipe}
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.46")!=1:
    raise RuntimeError("Original recipe patch expects v0.46 baseline")
props.write_text(s.replace("mod_version=1.5.0-restored.46",
                           "mod_version=1.5.0-restored.47"), encoding="utf-8")
(root/"cp1_original_recipe_changes.json").write_text(
    json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
for name,info in report.items():
    print(f"ORIGINAL CP1 recipe {name}: {info['old_steps']} -> {info['original_steps']}"
          f" changed={info['changed']}")
print("PASS CP1: eight canonical historical spell part recipes restored")
