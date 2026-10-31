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
# The upstream Arcane Guardian already overrides hurt(). Retain its
# existing mechanics and move rune retaliation into a damage modifier.
import re
helper_header='    @Override\n    public boolean hurt(DamageSource source,float amount){'
if s.count(helper_header)!=1:
 raise RuntimeError("CP9 expected newly inserted rune hurt method")
s=s.replace(helper_header,
            '    private float cp9RuneMitigatedDamage(DamageSource source,float amount){',1)
helper_start=s.index('    private float cp9RuneMitigatedDamage(')
helper_end=s.index('    @Override\n    public void registerControllers(',helper_start)
helper=s[helper_start:helper_end].replace('return super.hurt(source,amount);','return amount;')
s=s[:helper_start]+helper+s[helper_end:]
pattern=re.compile(r'\bpublic\s+boolean\s+hurt\s*\(\s*DamageSource\s+(\w+)\s*,\s*float\s+(\w+)\s*\)\s*\{')
matches=list(pattern.finditer(s))
if len(matches)!=1:
 raise RuntimeError("CP9 expected exactly one original Arcane Guardian hurt method")
m=matches[0]
# Inject immediately before the original call to super.hurt, not before
# invulnerability/phase checks that may legitimately reject damage.
depth=1;cursor=m.end()
while depth and cursor<len(s):
 if s[cursor]=='{':depth+=1
 elif s[cursor]=='}':depth-=1
 cursor+=1
if depth:raise RuntimeError("CP9 Arcane Guardian hurt braces unbalanced")
body=s[m.end():cursor-1]
super_call=re.compile(r'return\s+super\.hurt\s*\(\s*'+re.escape(m.group(1))+
                      r'\s*,\s*'+re.escape(m.group(2))+r'\s*\)\s*;')
if len(super_call.findall(body))!=1:
 raise RuntimeError("CP9 Arcane Guardian original super.hurt call drift")
body=super_call.sub('return super.hurt('+m.group(1)+',cp9RuneMitigatedDamage('+
                    m.group(1)+','+m.group(2)+'));',body,count=1)
s=s[:m.end()]+body+s[cursor-1:]
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.173")!=1:raise RuntimeError("CP9 v1.74 needs v1.73")
props.write_text(t.replace("mod_version=1.5.0-restored.173","mod_version=1.5.0-restored.174"),encoding="utf-8")
print("CP9 v1.74 Arcane Guardian frontal runic retaliation and 20pct incoming damage mitigation staged")
