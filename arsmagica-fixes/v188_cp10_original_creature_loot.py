#!/usr/bin/env python3
"""CP10 v1.88: historical common/rare mob drops, no fabricated loot.
Historical source:
 Hecate rare Ender Essence (META_ENDER=9)
 Mana Elemental common Mana Cake, rare Arcane Essence (META_ARCANE=0)
 Water Elemental rare Water Essence (META_WATER=4)
 Earth/Fire/Darkling had no explicit historical drops.
Rare vanilla dropRareDrop chance is approximated to 2.5% and will be
cross-checked in final Survival; it is not presented as byte-identical.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v188_cp10_original_creature_loot.py upstream")
root=Path(sys.argv[1])
folder=root/"src/main/generated/data/arsmagicalegacy/loot_tables/entities"
folder.mkdir(parents=True,exist_ok=True)
def entry(item,affinity=None):
    d={"type":"minecraft:item","name":"arsmagicalegacy:"+item}
    if affinity:
        d["functions"]=[{"function":"minecraft:set_nbt",
            "tag":json.dumps({"arsmagicalegacy:affinity":
                "arsmagicalegacy:"+affinity},separators=(",",":"))}]
    return d
def pool(entity,chance=None):
    obj={"rolls":1,"bonus_rolls":0,"entries":[entity]}
    if chance is not None:
        obj["conditions"]=[{"condition":"minecraft:random_chance",
                            "chance":chance}]
    return obj
for name,pools in {
 "hecate":[pool(entry("affinity_essence","ender"),.025)],
 "darkling":[],
 "earth_elemental":[],
 "fire_elemental":[],
 "mana_elemental":[pool(entry("mana_cake")),
      pool(entry("affinity_essence","arcane"),.025)],
 "water_elemental":[pool(entry("affinity_essence","water"),.025)]
}.items():
    file=folder/(name+".json")
    if file.exists():raise RuntimeError("CP10 loot collision "+name)
    file.write_text(json.dumps({"type":"minecraft:entity","pools":pools},
                               indent=2)+"\n",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.187")!=1:
    raise RuntimeError("CP10 v1.88 follows v1.87")
p.write_text(s.replace("mod_version=1.5.0-restored.187",
                       "mod_version=1.5.0-restored.188"),encoding="utf-8")
print("CP10 v1.88 six mob loot table entries (3 historically rare essence, 1 Mana Cake), no dummy drops")
