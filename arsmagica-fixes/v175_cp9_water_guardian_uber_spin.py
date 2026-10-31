#!/usr/bin/env python3
"""CP9 v1.75 – Water Guardian clone/uber-attack feedback loop.

Historical EntityWaterGuardian: clones are disposable, striking a clone
destroys them and primes the master's special attack. The modern port
cleared clones but silently discarded the queued Uber attack. This
patch adds real server-side wide-area spin and stores its readiness in NBT.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v175_cp9_water_guardian_uber_spin.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/entity/ai/EclipseWaterUberSpinGoal.java"
if p.exists():raise RuntimeError("CP9 Water Uber Spin duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.AbstractBoss;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.WaterGuardian;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Triggered only by damage to the Water Guardian's illusion clones.
 * Performs a timed, animated spin nova on the authoritative server.
 * This restores the old clone -> uber special-attack causal chain.
 */
public final class EclipseWaterUberSpinGoal extends AbstractBossGoal<WaterGuardian> {
    public EclipseWaterUberSpinGoal(WaterGuardian boss){
        super(boss,AbstractBoss.Action.SPIN,24,36);
    }
    @Override public boolean canUse(){
        return boss.hasUberSpinReady() && !boss.isClone()
            && super.canUse();
    }
    @Override public void start(){
        boss.takeUberSpinReady();
        super.start();
    }
    @Override public void performTick(){
        if(!(boss.level() instanceof ServerLevel level))return;
        if(ticks%4==0)
            level.sendParticles(ParticleTypes.SPLASH,
                boss.getX(),boss.getY()+0.75,boss.getZ(),
                20,2.7,1.0,2.7,0.09);
    }
    @Override public void perform(){
        if(!(boss.level() instanceof ServerLevel level))return;
        for(LivingEntity victim:level.getEntitiesOfClass(LivingEntity.class,
              boss.getBoundingBox().inflate(5,2.0,5),
              e->e!=boss && !(e instanceof AbstractBoss) && e.isAlive())){
            Vec3 delta=victim.position().subtract(boss.position());
            if(delta.lengthSqr()>36 || !boss.hasLineOfSight(victim))continue;
            Vec3 planar=new Vec3(delta.x,0,delta.z);
            if(victim.hurt(boss.damageSources().mobAttack(boss),8f)){
                Vec3 away=planar.lengthSqr()<0.01
                    ?new Vec3(0,0,1):planar.normalize();
                victim.push(away.x*2.2,0.45,away.z*2.2);
                victim.hurtMarked=true;
            }
        }
        level.sendParticles(ParticleTypes.BUBBLE_POP,
            boss.getX(),boss.getY()+1,boss.getZ(),90,3,1,3,0.13);
    }
}
""",encoding="utf-8")
def patch(rel,old,new):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP9 v1.75 Water anchor drift "+rel+": "+repr(old[:100]))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
patch("common/entity/WaterGuardian.java",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.SpinGoal;",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.SpinGoal;\n"
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.EclipseWaterUberSpinGoal;")
patch("common/entity/WaterGuardian.java",
      "    private WaterGuardian clone2 = null;",
      """    private WaterGuardian clone2 = null;
    private boolean uberSpinReady;
    public boolean hasUberSpinReady(){return uberSpinReady;}
    public boolean takeUberSpinReady(){
        if(!uberSpinReady)return false;
        uberSpinReady=false;
        return true;
    }
    public void primeUberSpin(){if(!isClone())uberSpinReady=true;}""")
patch("common/entity/WaterGuardian.java",
      '        pCompound.putBoolean("IsClone", isClone());',
      '        pCompound.putBoolean("IsClone", isClone());\n'
      '        pCompound.putBoolean("CP9UberSpinReady",uberSpinReady);')
patch("common/entity/WaterGuardian.java",
      '        entityData.set(IS_CLONE, pCompound.getBoolean("IsClone"));',
      '        entityData.set(IS_CLONE, pCompound.getBoolean("IsClone"));\n'
      '        uberSpinReady=pCompound.getBoolean("CP9UberSpinReady");')
patch("common/entity/WaterGuardian.java",
      "        goalSelector.addGoal(1, new SpinGoal<>(this));",
      "        goalSelector.addGoal(0, new EclipseWaterUberSpinGoal(this));\n"
      "        goalSelector.addGoal(1, new SpinGoal<>(this));")
# Earlier CP layers can restructure the clone-damage branch. Prime the
# master's special spin at the unique hurt() entry, before the original
# clone clean-up logic executes. Do not replace that clean-up or the
# master's lightning/drowning damage branches.
import re
p=src/"common/entity/WaterGuardian.java"
s=p.read_text(encoding="utf-8")
hurt=re.compile(r"public\s+boolean\s+hurt\s*\(\s*DamageSource\s+pSource\s*,\s*float\s+pAmount\s*\)\s*\{")
hits=list(hurt.finditer(s))
if len(hits)!=1:
    raise RuntimeError("CP9 WaterGuardian hurt() signature missing or ambiguous")
start=hits[0].end()
depth=1
end=None
for i in range(start,len(s)):
    if s[i]=="{":depth+=1
    elif s[i]=="}":
        depth-=1
        if depth==0:
            end=i
            break
if end is None:raise RuntimeError("CP9 WaterGuardian hurt() braces unbalanced")
body=s[start:end]
if "master.primeUberSpin();" in body:
    raise RuntimeError("CP9 clone-to-master spin already patched")
if "master.clearClones()" not in body:
    raise RuntimeError("CP9 clone damage cleanup absent; cannot safely install spin")
guard="""
        // The historical clone hit primes a real special attack on its
        // master. Keep the pre-existing clone destruction and damage logic.
        if(!level().isClientSide() && isClone() && master!=null)
            master.primeUberSpin();
"""
s=s[:start]+guard+s[start:]
p.write_text(s,encoding="utf-8")
patch("common/entity/ai/CloneGoal.java",
      """    public void perform() {
        boss.setClones(spawnClone(), spawnClone());
    }""",
      """    public void perform() {
        if (boss.level().isClientSide() || boss.isClone())return;
        boss.setClones(spawnClone(), spawnClone());
    }""")
patch("common/entity/ai/CloneGoal.java",
      """        boss.level().addFreshEntity(clone);
        return clone;""",
      """        clone.setTarget(boss.getTarget());
        return boss.level().addFreshEntity(clone)?clone:null;""")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.174")!=1:raise RuntimeError("v1.75 follows v1.74")
props.write_text(s.replace("mod_version=1.5.0-restored.174","mod_version=1.5.0-restored.175"),encoding="utf-8")
print("CP9 v1.75 Water Guardian clone-triggered saved Uber Spin and safe clone spawn staged (not built)")
