#!/usr/bin/env python3
"""CP9 v1.78: restore the ORIGINAL 30% rare Guardian equipment loot rolls
for the nine already functionally registered items. No fake reward
substitutes: Air Guardian's Air Sled depends on the real flight entity
scheduled for CP12 and is deliberately NOT added until that exists.
Original Mithion source Earth/Water/Winter drops are not player gated;
the seven other implemented equipment drops require a player kill.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v178_cp9_original_rare_boss_loot.py upstream")
root=Path(sys.argv[1])
loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/entities"
rewards={
 "arcane":("arcane_guardian_spellbook",True),
 "earth":("earth_armor",False),
 "ender":("ender_boots",True),
 "fire":("fire_ears",True),
 "ice":("winter_arm",False),
 "life":("life_ward",True),
 "lightning":("lightning_charm",True),
 "nature":("nature_scythe",True),
 "water":("water_orbs",False)
}
for boss,(name,playerKill) in rewards.items():
 p=loot/(boss+"_guardian.json")
 d=json.loads(p.read_text(encoding="utf-8"))
 if len(d.get("pools",[]))!=2:raise RuntimeError("CP9 reward loot schema changed: "+boss)
 cond=[{"condition":"minecraft:random_chance","chance":0.3}]
 if playerKill:cond.insert(0,{"condition":"minecraft:killed_by_player"})
 d["pools"].append({"rolls":1,"bonus_rolls":0,
     "conditions":cond,
     "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:"+name}]})
 p.write_text(json.dumps(d,indent=2)+"\n",encoding="utf-8")
# Air Sled remains player-kill 30% pending CP12 EntityAirSled
# and original ItemAirSled; never insert a missing item into loot.
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.177")!=1:raise RuntimeError("CP9 v1.78 requires v1.77")
p.write_text(s.replace("mod_version=1.5.0-restored.177","mod_version=1.5.0-restored.178"),encoding="utf-8")
print("CP9 v1.78 nine historical 30pct rare Guardian rewards staged; Air Sled genuine flight item awaits CP12")
