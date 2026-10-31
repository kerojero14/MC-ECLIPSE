#!/usr/bin/env python3
"""CP12 v2.20 – historical Slipstream Generator 3x3 recipe, fractional
fuel save correctness and no-grief player standing checks.

Mithion BlocksCommonProxy recipe:
 WWW / FAF / WWW
 W Witchwood Log, F Feather, A Air Affinity Essence
The existing 1.20.1 affinity essence item is NBT-subtyped, so the recipe
uses the established Forge partial-NBT ingredient (NOT a plain essence).
As before, Sled is a rare Guardian drop, not craftable.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v220_cp12_slipstream_original_recipe_and_fuel.py upstream")
root=Path(sys.argv[1])
path=root/"src/main/generated/data/arsmagicalegacy/recipes/slipstream_generator.json"
path.parent.mkdir(parents=True,exist_ok=True)
if path.exists():raise RuntimeError("Slipstream generator recipe collision")
path.write_text(json.dumps({
 "type":"minecraft:crafting_shaped",
 "category":"misc",
 "pattern":["WWW","FAF","WWW"],
 "key":{
   "W":{"item":"arsmagicalegacy:witchwood_log"},
   "F":{"item":"minecraft:feather"},
   "A":{"type":"forge:partial_nbt","item":"arsmagicalegacy:affinity_essence",
        "nbt":json.dumps({"arsmagicalegacy:affinity":"arsmagicalegacy:air"},
                         separators=(",",":"))}},
 "result":{"item":"arsmagicalegacy:slipstream_generator","count":1},
 "show_notification":True
},indent=2)+"\n",encoding="utf-8")
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/slipstream/EclipseSlipstreamGeneratorBlockEntity.java"
s=p.read_text(encoding="utf-8")
old="""        if(!(level instanceof ServerLevel server)||server.getGameTime()%1!=0)return;"""
new="""        if(!(level instanceof ServerLevel server))return;"""
if s.count(old)!=1:raise RuntimeError("Slipstream redundant tick condition drift")
s=s.replace(old,new,1)
old="""            lift.fuelFraction=next-debit;
            if(debit>0)lift.setChanged();"""
new="""            lift.fuelFraction=next-debit;
            // Fractional fuel is real state, even when the next 0.25 unit
            // has not yet crossed an integer boundary. Save each tick so
            // logout/restart cannot reset the partial billing accumulator.
            lift.setChanged();"""
if s.count(old)!=1:raise RuntimeError("Slipstream fractional NBT save anchor drift")
s=s.replace(old,new,1)
p.write_text(s,encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.219")!=1:raise RuntimeError("CP12 v2.20 follows v2.19")
p.write_text(s.replace("mod_version=1.5.0-restored.219","mod_version=1.5.0-restored.220"),encoding="utf-8")
print("CP12 v2.20 exact original Slipstream recipe with air essence NBT; each quarter-power debt persisted. Source only.")
