#!/usr/bin/env python3
"""CP9 v1.68 – recover the historical Fire Guardian Dive + Nova phase action.
Align the passive fire shield to original 2 damage rather than the current
port's 8/tick and restore fire-damage -> heal. All offensive effects remain
server-side. Dive has a 300-tick actual cooldown, 30-tick telegraph,
and fire nova. No Forge build or actions run.
"""
from pathlib import Path
import re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v168_cp9_fire_dive_nova.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/entity/ai/EclipseFireDiveGoal.java"
if p.exists():
    existing=p.read_text(encoding="utf-8")
    if ("package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai;"
            not in existing or not re.search(
                r"\bclass\s+EclipseFireDiveGoal\s+extends\s+AbstractBossGoal\s*<",existing)):
        raise RuntimeError("CP9 unexpected existing Fire Dive goal class")
    print("CP9 updating compatible existing Fire Dive goal")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.AbstractBoss;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.FireGuardian;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSounds;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Port of historical EntityAIDive & Fire Guardian's 30-tick nova.
 * Distinct from Flamethrower/FireRain. The 300-tick cooldown matches
 * the source AI; a real upward leap precedes the AoE burst.
 */
public final class EclipseFireDiveGoal extends AbstractBossGoal<FireGuardian> {
    private int nextAvailableTick=0;
    public EclipseFireDiveGoal(FireGuardian boss){
        super(boss,AbstractBoss.Action.SPIN,30,2);
    }
    @Override public boolean canUse(){
        return boss.tickCount>=nextAvailableTick
            && boss.getTarget()!=null && boss.distanceToSqr(boss.getTarget())<=256
            && super.canUse();
    }
    @Override public void start(){
        super.start();
        if(!boss.level().isClientSide()){
            Vec3 toward=boss.getLookAngle();
            boss.setDeltaMovement(toward.x*.35,1.0,toward.z*.35);
            boss.hurtMarked=true;
        }
    }
    @Override public void performTick(){
        if(!(boss.level() instanceof ServerLevel level))return;
        LivingEntity target=boss.getTarget();
        if(target==null || !target.isAlive())return;
        if(ticks>=11 && ticks<=24){
            Vec3 delta=target.position().subtract(boss.position());
            if(delta.lengthSqr()>0.01){
                Vec3 speed=delta.normalize().scale(0.72);
                boss.setDeltaMovement(speed.x,Math.max(-0.8,speed.y),speed.z);
                boss.hurtMarked=true;
            }
        }
        if(ticks%5==0)level.sendParticles(ParticleTypes.FLAME,
            boss.getX(),boss.getY()+0.5,boss.getZ(),8,1.2,0.8,1.2,0.04);
    }
    @Override public void perform(){
        if(!(boss.level() instanceof ServerLevel level))return;
        level.playSound(null,boss,AMSounds.FIRE_GUARDIAN_NOVA.get(),
            SoundSource.HOSTILE,1f,0.65f+boss.getRandom().nextFloat()*.35f);
        level.sendParticles(ParticleTypes.FLAME,
            boss.getX(),boss.getY()+0.5,boss.getZ(),80,3,1.5,3,0.10);
        level.sendParticles(ParticleTypes.EXPLOSION,
            boss.getX(),boss.getY()+0.5,boss.getZ(),5,2,1,2,0.02);
        for(LivingEntity enemy:level.getEntitiesOfClass(LivingEntity.class,
                 boss.getBoundingBox().inflate(4,2,4),
                 e->e!=boss && !(e instanceof AbstractBoss) && e.isAlive())){
            if(boss.distanceToSqr(enemy)>25)continue;
            if(enemy.hurt(boss.damageSources().onFire(),2f))
                enemy.setSecondsOnFire(3);
        }
    }
    @Override public void stop(){
        nextAvailableTick=boss.tickCount+300;
        super.stop();
    }
}
""",encoding="utf-8")
def patch(relative,old,new):
    path=src/relative;s=path.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("CP9 v1.68 source drift "+relative+" "+repr(old[:100]))
    path.write_text(s.replace(old,new,1),encoding="utf-8")
patch("common/entity/FireGuardian.java",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.FlamethrowerGoal;",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.FlamethrowerGoal;\n"
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.EclipseFireDiveGoal;")
patch("common/entity/FireGuardian.java",
      "        goalSelector.addGoal(1, new FlamethrowerGoal(this));",
      "        goalSelector.addGoal(1, new FlamethrowerGoal(this));\n"
      "        goalSelector.addGoal(1, new EclipseFireDiveGoal(this));")
patch("common/entity/FireGuardian.java",
      """        for (Player p : level().players()) {
            if (distanceToSqr(p) < 9) {
                p.hurt(damageSources().onFire(), 8);
            }
        }""",
      """        // The historical doFlameShield inflicts TWO fire damage per
        // tick, only on the server. This is not a second nova attack.
        if(!level().isClientSide())
            for (Player p : level().players()) {
                if(p.isAlive() && distanceToSqr(p) < 9)
                    p.hurt(damageSources().onFire(), 2f);
            }""")
# Insert at the method entry instead of requiring the original upstream
# freezing/return block verbatim: earlier restoration overlays have already
# modified that method. Keep their drowning/freezing and other logic intact.
fire=src/"common/entity/FireGuardian.java"
body=fire.read_text(encoding="utf-8")
import re
method=re.compile(r"(public\s+boolean\s+hurt\s*\(\s*DamageSource\s+pSource\s*,\s*float\s+pAmount\s*\)\s*\{)")
found=list(method.finditer(body))
if len(found)!=1:
    raise RuntimeError("CP9 FireGuardian hurt method missing or ambiguous")
# Ensure no existing fire-specific healing guard in the method, or we might
# double-heal. Use the start of the following method as the upper boundary.
section=body[found[0].end():]
following=section.find("    @Override")
if following<0:
    raise RuntimeError("CP9 unexpected FireGuardian hurt method boundary")
hurt_body=section[:following]
if "pSource.is(DamageTypeTags.IS_FIRE)" in hurt_body:
    if "heal(pAmount)" not in hurt_body:
        raise RuntimeError("CP9 pre-existing FireGuardian fire handling differs")
    print("CP9 existing FireGuardian fire healing already present")
else:
    insertion=("""
        // Historical Fire Guardian converts direct fire damage into healing.
        // Do not suppress the existing drowning/freezing and other checks.
        if(pSource.is(DamageTypeTags.IS_FIRE)){
            if(!level().isClientSide())heal(pAmount);
            return false;
        }
""")
    body=body[:found[0].end()]+insertion+body[found[0].end():]
    fire.write_text(body,encoding="utf-8")
patch("common/entity/FireGuardian.java",
      """                createActionAnimationController("fire_guardian", "cast", Action.LONG_CAST)""",
      """                createActionAnimationController("fire_guardian", "cast", Action.LONG_CAST),
                // Existing original-compatible cast clip used during Dive
                // rather than requesting a missing animation name.
                createActionAnimationController("fire_guardian", "cast", Action.SPIN)""")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.167")!=1:raise RuntimeError("CP9 v1.68 follows v1.67")
props.write_text(s.replace("mod_version=1.5.0-restored.167","mod_version=1.5.0-restored.168"),encoding="utf-8")
print("CP9 v1.68 historical Fire Dive/Nova AI + original fire shield/healing source implemented; no Forge build")
