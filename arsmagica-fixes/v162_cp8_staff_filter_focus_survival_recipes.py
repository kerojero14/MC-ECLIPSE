#!/usr/bin/env python3
"""CP8 v1.62 – Survival crafting for three historical Seer target Foci and
the port-only three-tier rechargeable Staff items. The original AM2 1.7.10
source gives Player 'L/F', Creature ' P /LFT/ W ', Item ' C /PFS/ W '.
Item and Creature source mistakenly map B/T where L/P/S are used; this
patch supplies those intended material bindings but explicitly does NOT
claim a binary 1.10.2 recipe match. Staff tier recipes are port extensions.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v162_cp8_staff_filter_focus_survival_recipes.py upstream")
root=Path(sys.argv[1])
recipes=root/"src/main/generated/data/arsmagicalegacy/recipes"
recipes.mkdir(parents=True,exist_ok=True)
def shaped(name,pattern,keys):
    path=recipes/(name+".json")
    if path.exists():raise RuntimeError("CP8 duplicate Survival recipe "+name)
    path.write_text(json.dumps({
      "type":"minecraft:crafting_shaped",
      "pattern":pattern,
      "key":keys,
      "result":{"item":"arsmagicalegacy:"+name}
    },indent=2)+"\n",encoding="utf-8")
def item(id):return {"item":id}
# Historical Life Essence data = essence metadata 8. The Forge NBT
# ingredient checks the actual port's affinity key rather than accepting
# arbitrary affinity essences as if they were Life Essence.
shaped("player_focus",["L","F"],{
    "L":{"type":"forge:nbt","item":"arsmagicalegacy:affinity_essence",
         "nbt":json.dumps({"arsmagicalegacy:affinity":"arsmagicalegacy:life"},separators=(",",":"))},
    "F":item("arsmagicalegacy:standard_focus")
})
# Historic ItemCreatureFocus: " P "/"LFT"/" W " (B wrongly declared).
shaped("creature_focus",[" P ","LFT"," W "],{
    "P":item("minecraft:porkchop"),"L":item("minecraft:leather"),
    "F":item("arsmagicalegacy:standard_focus"),
    "T":item("minecraft:feather"),"W":item("minecraft:white_wool")
})
# Historic ItemItemFocus: " C "/"PFS"/" W " (B and T wrongly declared).
shaped("item_focus",[" C ","PFS"," W "],{
    "C":item("minecraft:cobblestone"),"P":item("minecraft:stone_pickaxe"),
    "F":item("arsmagicalegacy:standard_focus"),
    "S":item("minecraft:iron_shovel"),"W":item("minecraft:crafting_table")
})
# Staff tier variants are an explicitly MODERN port extension. The older
# public AM2 source only registers Magitech Staff; these cannot be claimed
# as its unmodified historical 1.10.2 crafting patterns.
shaped("spell_staff_lesser",[" F "," S "," S "],{
    "F":item("arsmagicalegacy:lesser_focus"),"S":item("minecraft:blaze_rod")
})
shaped("spell_staff_standard",[" F "," L "," R "],{
    "F":item("arsmagicalegacy:standard_focus"),
    "L":item("arsmagicalegacy:spell_staff_lesser"),
    "R":item("minecraft:redstone_block")
})
shaped("spell_staff_greater",[" F "," S "," E "],{
    "F":item("arsmagicalegacy:greater_focus"),
    "S":item("arsmagicalegacy:spell_staff_standard"),
    "E":item("minecraft:ender_eye")
})
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.161")!=1:raise RuntimeError("CP8 v1.62 must follow v1.61")
props.write_text(s.replace("mod_version=1.5.0-restored.161",
                           "mod_version=1.5.0-restored.162"),encoding="utf-8")
print("CP8 v1.62 six survival recipes staged: original-inspired filter Focus and explicitly port-only Staff tiers.")
