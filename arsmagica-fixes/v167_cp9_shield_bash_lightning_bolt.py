#!/usr/bin/env python3
"""CP9 v1.67 – restore two genuine AM2 boss actions missing from 1.20.1:
Nature Guardian's Shield Bash and Lightning Guardian's strike-bolt attack.

Mapped from Mithion EntityAIShieldBash/EntityAILightningBolt. These are
real server-driven AI goals with actual knockback/damage/particles/sounds,
NOT new boss entities or decorative effect stubs. No CI executed.
"""
from pathlib import Path
import re,sys
if len(sys.argv)!=2: raise SystemExit("Usage: v167_cp9_shield_bash_lightning_bolt.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def create(relative,body):
    p=src/relative
    p.parent.mkdir(parents=True,exist_ok=True)
    if p.exists():
        existing=p.read_text(encoding="utf-8")
        klass=re.escape(p.stem)
        expected_package="package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai;"
        if expected_package not in existing or not re.search(
            r"\\bclass\\s+"+klass+r"\\s+extends\\s+AbstractBossGoal\\s*<",existing
        ):
            raise RuntimeError("CP9 unexpected existing Java class "+relative)
        print("CP9 updating compatible existing boss AI goal:",relative)
    p.write_text(body,encoding="utf-8")
def patch(relative,before,after):
    p=src/relative;s=p.read_text(encoding="utf-8")
    if s.count(before)!=1:raise RuntimeError("CP9 v1.67 anchor drift "+relative+" "+repr(before[:105]))
    p.write_text(s.replace(before,after,1),encoding="utf-8")

create("common/entity/ai/EclipseNatureShieldBashGoal.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.AbstractBoss;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.NatureGuardian;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Historic EntityAIShieldBash: target inside 4 blocks, after 12 ticks
 * directional wide knockback (4 horizontal, 0.325 vertical) and 2 mob
 * damage. Runs only on the server; sends vanilla velocity synchronization.
 * Uses the existing STRIKE animation to avoid inventing a broken geo action.
 */
public final class EclipseNatureShieldBashGoal extends AbstractBossGoal<NatureGuardian> {
    public EclipseNatureShieldBashGoal(NatureGuardian boss){
        super(boss,AbstractBoss.Action.STRIKE,13,10);
    }
    @Override public boolean canUse(){
        return super.canUse() && boss.getTarget()!=null
            && boss.distanceToSqr(boss.getTarget())<=16
            && boss.distanceToSqr(boss.getTarget())>=2;
    }
    @Override public void perform(){
        if(!(boss.level() instanceof ServerLevel level))return;
        Vec3 forward=boss.getLookAngle();
        Vec3 horizontal=new Vec3(forward.x,0,forward.z).normalize();
        if(horizontal.lengthSqr()<0.01)return;
        Vec3 center=boss.position().add(horizontal.scale(2.0));
        int hits=0;
        for(LivingEntity enemy:level.getEntitiesOfClass(LivingEntity.class,
                boss.getBoundingBox().inflate(4.5,2.5,4.5),
                e->e!=boss && !(e instanceof AbstractBoss) && e.isAlive())){
            Vec3 to=enemy.position().subtract(boss.position());
            Vec3 planar=new Vec3(to.x,0,to.z);
            if(planar.lengthSqr()>20.25
                || enemy.distanceToSqr(center)>18.0)continue;
            if(planar.lengthSqr()>0.04 &&
                planar.normalize().dot(horizontal)<-0.15)continue;
            if(!boss.hasLineOfSight(enemy))continue;
            Vec3 away=planar.lengthSqr()<0.01?horizontal:planar.normalize();
            if(enemy.hurt(boss.damageSources().mobAttack(boss),2.0f)){
                enemy.push(away.x*4,0.325,away.z*4);
                enemy.hurtMarked=true;
                hits++;
            }
        }
        if(hits>0)
            level.sendParticles(ParticleTypes.POOF,
                center.x,center.y+0.5,center.z,12,1.3,0.4,1.3,0.05);
    }
}
""")
create("common/entity/ai/EclipseLightningBoltStrikeGoal.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.AbstractBoss;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.LightningGuardian;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSounds;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;

/** Historical EntityAILightningBolt: 15 tick strike window, 7-tick
 * action windup, up to 20 block visible target, 80% chance of a
 * direct 3-damage electric bolt rather than an entire terrain-burning
 * lightning entity. Server-only damage/particles and attributed attack.
 */
public final class EclipseLightningBoltStrikeGoal
        extends AbstractBossGoal<LightningGuardian> {
    public EclipseLightningBoltStrikeGoal(LightningGuardian boss){
        super(boss,AbstractBoss.Action.STRIKE,7,8);
    }
    @Override public boolean canUse(){
        LivingEntity target=boss.getTarget();
        return super.canUse() && target!=null
          && boss.distanceToSqr(target)<=400
          && boss.hasLineOfSight(target);
    }
    @Override public void perform(){
        if(!(boss.level() instanceof ServerLevel level))return;
        LivingEntity target=boss.getTarget();
        if(target==null || !target.isAlive()
           || boss.distanceToSqr(target)>400
           || !boss.hasLineOfSight(target))return;
        level.playSound(null,boss,AMSounds.LIGHTNING_GUARDIAN_ATTACK.get(),
                        SoundSource.HOSTILE,1f,0.65f+boss.getRandom().nextFloat()*0.5f);
        // Client rendering is driven by server-sent vanilla particles.
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
            target.getX(),target.getEyeY(),target.getZ(),
            22,0.4,0.65,0.4,0.1);
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK,
            boss.getX(),boss.getEyeY(),boss.getZ(),
            10,0.4,0.4,0.4,0.1);
        if(boss.getRandom().nextFloat()<0.8f){
            boolean damaged=target.hurt(boss.damageSources().mobAttack(boss),3f);
            if(damaged && target instanceof Player player
               && !player.getAbilities().instabuild){
                if(player.isPassenger())player.stopRiding();
                // Historical strike interrupts non-creative flight.
                if(player.getAbilities().flying){
                    player.getAbilities().flying=false;
                    player.onUpdateAbilities();
                }
            }
        }
    }
}
""")
patch("common/entity/NatureGuardian.java",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.ThrowScytheGoal;",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.ThrowScytheGoal;\n"
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.EclipseNatureShieldBashGoal;")
patch("common/entity/NatureGuardian.java",
      "        goalSelector.addGoal(1, new ThrowScytheGoal(this));",
      "        goalSelector.addGoal(1, new ThrowScytheGoal(this));\n"
      "        goalSelector.addGoal(1, new EclipseNatureShieldBashGoal(this));")
patch("common/entity/LightningGuardian.java",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.LightningRodGoal;",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.LightningRodGoal;\n"
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.EclipseLightningBoltStrikeGoal;")
patch("common/entity/LightningGuardian.java",
      "        goalSelector.addGoal(1, new StaticGoal(this));",
      "        goalSelector.addGoal(1, new StaticGoal(this));\n"
      "        goalSelector.addGoal(1, new EclipseLightningBoltStrikeGoal(this));")
patch("common/entity/LightningGuardian.java",
      '                createActionAnimationController("lightning_guardian", "spin", Action.SPIN)',
      '                createActionAnimationController("lightning_guardian", "spin", Action.SPIN),\n'
      '                createActionAnimationController("lightning_guardian", "cast", Action.STRIKE)')
props=root/"gradle.properties";t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.166")!=1:raise RuntimeError("CP9 v1.67 requires CP8 v1.66")
props.write_text(t.replace("mod_version=1.5.0-restored.166",
                           "mod_version=1.5.0-restored.167"),encoding="utf-8")
print("CP9 v1.67 Nature Shield Bash and Lightning Strike AI implemented in existing boss entities (unbuilt)")
