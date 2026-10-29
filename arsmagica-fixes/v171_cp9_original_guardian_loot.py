#!/usr/bin/env python3
"""CP9 v1.71 – original Guardian baseline loot from historical dropFewItems.
Ten entities already have generated loot tables, but all only gave one
affinity essence. Restore uniform 0..3 essence plus correct colored
Infinity Orb on PLAYER kill. Rare 30% special equipment is separate
CP9 work: those exact historical items are not yet all registered.
Original source: Mithion/ArsMagica2 Entity*Guardian.dropFewItems.
Modern NBT: ISkillPointItem uses `arsmagicalegacy:skill_point`.
No Forge build, Actions or gameplay test.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v171_cp9_original_guardian_loot.py arsmagica-upstream")
root=Path(sys.argv[1])
lootdir=root/"src/main/generated/data/arsmagicalegacy/loot_tables/entities"
ORIGINAL_ORB={
    "air":"green", "arcane":"green", "earth":"blue", "ender":"red",
    "fire":"red", "ice":"red", "life":"green", "lightning":"green",
    "nature":"red", "water":"blue"
}
for boss,tier in ORIGINAL_ORB.items():
    path=lootdir/(boss+"_guardian.json")
    doc=json.loads(path.read_text(encoding="utf-8"))
    pools=doc.get("pools",[])
    if len(pools)!=1:raise RuntimeError("CP9 boss loot changed or previously patched "+boss)
    pool=pools[0]
    if len(pool.get("entries",[]))!=1 or pool["entries"][0].get("name")!="arsmagicalegacy:affinity_essence":
        raise RuntimeError("CP9 unexpected original essence loot entry "+boss)
    entry=pool["entries"][0]
    oldfn=entry.get("functions",[])
    if len(oldfn)!=1 or oldfn[0].get("function")!="minecraft:set_nbt" or        boss not in oldfn[0].get("tag",""):
        raise RuntimeError("CP9 affinity NBT mismatch "+boss)
    # Historical nextInt(4) generated between 0 and 3 of the actual
    # affinity essence, not the fixed one-item upstream placeholder.
    entry["functions"].append({
       "function":"minecraft:set_count",
       "count":{"type":"minecraft:uniform","min":0,"max":3}
    })
    # Metadata red/blue/green becomes a REAL NBT skill point type.
    # This NBT field comes straight from upstream ISkillPointItem.
    tag=json.dumps({"arsmagicalegacy:skill_point":"arsmagicalegacy:"+tier},
                   separators=(",",":"))
    doc["pools"].append({
       "rolls":1,
       "bonus_rolls":0,
       "conditions":[{"condition":"minecraft:killed_by_player"}],
       "entries":[{
          "type":"minecraft:item",
          "name":"arsmagicalegacy:infinity_orb",
          "functions":[{"function":"minecraft:set_nbt","tag":tag}]
       }]
    })
    path.write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.170")!=1:
    raise RuntimeError("CP9 v1.71 follows v1.70")
p.write_text(s.replace("mod_version=1.5.0-restored.170",
                       "mod_version=1.5.0-restored.171"),encoding="utf-8")
print("CP9 v1.71: 10 original 0..3 affinity essence and colored Infinity-Orb loot patterns installed")
