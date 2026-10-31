#!/usr/bin/env python3
"""CP9 v1.80 – make existing returning Guardian projectiles actually tick
and preserve the unique dropped relic stack when owner unloads/logs off.

NatureScythe and WintersGrasp in the 1.20.1 upstream override Entity.tick()
without super.tick(), so tickCount may not advance and return conditions
can become unreachable. This patch is essential for CP9 rare reward items.
It also prevents silent permanent loss on disconnect / dimension change.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v180_cp9_returning_relic_projectile_safety.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity"
for name in ("NatureScythe","WintersGrasp"):
 p=src/(name+".java")
 s=p.read_text(encoding="utf-8")
 # Prior restoration layers can rewrite the owner-loss branch, so an
 # exact multiline text match is unsafe. Insert one defensive early guard
 # at the tick entry, preserving all pre-existing hit/return behavior.
 old="""    @Override
    public void tick() {
"""
 if s.count(old)!=1:raise RuntimeError("CP9 projectile tick drift "+name)
 new="""    @Override
    public void tick() {
        super.tick(); // advances real Entity tickCount and lifecycle
        // Returning relics must not vanish when their owner dies, unloads
        // or changes dimension. The item is materialized exactly once
        // on the server, followed immediately by projectile removal.
        if(getOwner()==null || getOwner().isDeadOrDying()){
            if(!level().isClientSide() && !getStack().isEmpty()){
                ItemEntity dropped=new ItemEntity(level(),
                    getX(),getY(),getZ(),getStack().copy());
                level().addFreshEntity(dropped);
            }
            remove(RemovalReason.KILLED);
            return;
        }
"""
 s=s.replace(old,new,1)
 p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.179")!=1:raise RuntimeError("CP9 v1.80 follows v1.79")
props.write_text(s.replace("mod_version=1.5.0-restored.179","mod_version=1.5.0-restored.180"),encoding="utf-8")
print("CP9 v1.80 returning Nature Scythe and Winter Arm tick and owner-loss/drop safety staged")
