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
    if not isinstance(pools,list) or not pools:
        raise RuntimeError("CP9 missing original boss pools "+boss)
    # Previous restoration overlays may add legitimate boss equipment pools.
    # Find the ONE historical affinity essence entry, without assuming it is
    # the only pool or silently discarding pre-existing special loot.
    matches=[
        (pool,entry)
        for pool in pools if isinstance(pool,dict)
        for entry in pool.get("entries",[])
        if isinstance(entry,dict)
        and entry.get("type")=="minecraft:item"
        and entry.get("name")=="arsmagicalegacy:affinity_essence"
    ]
    if len(matches)!=1:
        raise RuntimeError("CP9 expected one boss affinity essence entry "+boss+
                           ", found "+str(len(matches)))
    pool,entry=matches[0]
    oldfn=entry.get("functions",[])
    if not isinstance(oldfn,list) or not any(
         fn.get("function")=="minecraft:set_nbt"
         and boss in fn.get("tag","")
         for fn in oldfn if isinstance(fn,dict)
    ):
        raise RuntimeError("CP9 affinity NBT mismatch "+boss)
    # The historical 0..3 amount belongs to the essence entry only.
    counts=[fn for fn in oldfn if isinstance(fn,dict)
            and fn.get("function")=="minecraft:set_count"]
    desired={"function":"minecraft:set_count",
             "count":{"type":"minecraft:uniform","min":0,"max":3}}
    if not counts:
        oldfn.append(desired)
    elif len(counts)!=1 or counts[0].get("count")!=desired["count"]:
        raise RuntimeError("CP9 conflicting essence amount "+boss)
    # Do not award the Infinity Orb twice when a previous layer already
    # supplied it. Validate the player-kill gate and exact skill-point NBT.
    tag=json.dumps({"arsmagicalegacy:skill_point":"arsmagicalegacy:"+tier},
                   separators=(",",":"))
    orb_pools=[pool for pool in pools if isinstance(pool,dict)
        and any(isinstance(entry,dict) and
                entry.get("name")=="arsmagicalegacy:infinity_orb"
                for entry in pool.get("entries",[]))]
    if orb_pools:
        if len(orb_pools)!=1:
            raise RuntimeError("CP9 multiple Infinity Orb loot pools "+boss)
        orb=orb_pools[0]
        entries=[x for x in orb.get("entries",[]) if isinstance(x,dict)
                 and x.get("name")=="arsmagicalegacy:infinity_orb"]
        if len(entries)!=1 or not any(
              condition.get("condition")=="minecraft:killed_by_player"
              for condition in orb.get("conditions",[])
              if isinstance(condition,dict)):
            raise RuntimeError("CP9 preexisting orb is not player-kill gated "+boss)
        orbfns=entries[0].get("functions",[])
        if not any(fn.get("function")=="minecraft:set_nbt"
                   and fn.get("tag")==tag for fn in orbfns
                   if isinstance(fn,dict)):
            raise RuntimeError("CP9 preexisting orb tier mismatch "+boss)
        print("CP9 preserved verified existing Infinity Orb pool:",boss)
    else:
        pools.append({
           "rolls":1,
           "bonus_rolls":0,
           "conditions":[{"condition":"minecraft:killed_by_player"}],
           "entries":[{
              "type":"minecraft:item",
              "name":"arsmagicalegacy:infinity_orb",
              "functions":[{"function":"minecraft:set_nbt","tag":tag}]
           }]
        })
    doc["pools"]=pools
    path.write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.170")!=1:
    raise RuntimeError("CP9 v1.71 follows v1.70")
p.write_text(s.replace("mod_version=1.5.0-restored.170",
                       "mod_version=1.5.0-restored.171"),encoding="utf-8")
print("CP9 v1.71: 10 original 0..3 affinity essence and colored Infinity-Orb loot patterns installed")
