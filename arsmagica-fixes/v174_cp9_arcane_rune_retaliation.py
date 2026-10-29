#!/usr/bin/env python3
"""CP9 v1.74 – restore Arcane Guardian frontal rune retaliation.

Original EntityArcaneGuardian.checkRuneRetaliation: directional runic
guard around the boss reacts to a nearby attacker, pushes ~2.5 blocks
horizontally / 0.325 vertically and counterhits for 2, while the
incoming frontal hit is reduced to 80%. The old GUI rune rotation is
not present in current 1.20.1 renderer, so boss facing is the temporary
sector direction; documented as original-inspired, not full visual parity.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v174_cp9_arcane_rune_retaliation.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity/ArcaneGuardian.java"
s=p.read_text(encoding="utf-8")
def once(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("CP9 Arcane Rune anchor changed: "+repr(old[:75]))
 s=s.replace(old,new,1)
once("import net.minecraft.world.entity.EntityType;",
"""import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.phys.Vec3;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.core.particles.ParticleTypes;""")
old="""    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {"""
new="""    @Override
    public boolean hurt(DamageSource source,float amount){
        Entity attacker=source.getEntity();
        if(attacker!=null && attacker!=this && !(attacker instanceof AbstractBoss)
            && !level().isClientSide()
            && distanceToSqr(attacker)<9
            && attacker.isAlive() && !attacker.isSpectator()){
            Vec3 forward=getLookAngle();
            Vec3 v=attacker.position().subtract(position());
            Vec3 planar=new Vec3(v.x,0,v.z);
            Vec3 front=new Vec3(forward.x,0,forward.z);
            if(planar.lengthSqr()>0.0001 && front.lengthSqr()>0.0001
                && planar.normalize().dot(front.normalize())>0.866
                && hasLineOfSight(attacker)){
                Vec3 outward=planar.normalize();
                attacker.push(outward.x*2.5,0.325,outward.z*2.5);
                attacker.hurtMarked=true;
                attacker.hurt(damageSources().mobAttack(this),2f);
                if(level() instanceof ServerLevel sl)
                    sl.sendParticles(ParticleTypes.ENCHANT,
                        getX(),getY()+1.25,getZ(),20,1.0,0.9,1.0,0.1);
                // Historical frontal rune also mitigates the triggering hit.
                amount*=0.8f;
            }
        }
        return super.hurt(source,amount);
    }

    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {"""
once(old,new)
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.173")!=1:raise RuntimeError("CP9 v1.74 needs v1.73")
props.write_text(t.replace("mod_version=1.5.0-restored.173","mod_version=1.5.0-restored.174"),encoding="utf-8")
print("CP9 v1.74 Arcane Guardian frontal runic retaliation and 20pct incoming damage mitigation staged")
