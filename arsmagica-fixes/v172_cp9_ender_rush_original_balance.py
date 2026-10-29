#!/usr/bin/env python3
"""CP9 v1.72 – repair broken Ender Rush parity and dangerous repeated hits.

Historical EntityAIEnderRush: 30-tick telegraph, 18..30 rushing window,
up to 5 blocks per movement, 15 damage on a melee hit, 200 healing ONLY
on a kill, and a 60-tick post-action cooldown.
Port used 8 damage + 4 heal on EVERY tick with no cooldown. Fail-closed
collision/load checks keep the original feel without teleporting into walls.
No Java build or Forge GameTests run.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v172_cp9_ender_rush_original_balance.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/entity/ai/EnderRushGoal.java"
s=p.read_text(encoding="utf-8")
if "public class EnderRushGoal extends AbstractBossGoal<EnderGuardian>" not in s:
    raise RuntimeError("CP9 unexpected EnderRushGoal location")
if "boss.heal(4);" not in s or "super(boss, AbstractBoss.Action.LONG_CAST, 20)" not in s:
    raise RuntimeError("CP9 EnderRush implementation already changed – do not blindly overwrite")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.AbstractBoss;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EnderGuardian;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Historical EntityAIEnderRush:
 * 30-tick action; 18-30 rapid, bounded 5-block steps; one 15-damage hit;
 * 200 heal only if that hit actually killed the enemy; 60-tick cooldown.
 * No client-side target damage or blind teleport into unloaded/wall chunks.
 */
public class EnderRushGoal extends AbstractBossGoal<EnderGuardian> {
    private int nextReadyTick;
    private boolean hitThisAction;
    public EnderRushGoal(EnderGuardian boss){
        super(boss,AbstractBoss.Action.LONG_CAST,30,0);
    }
    @Override public boolean canUse(){
        LivingEntity target=boss.getTarget();
        return boss.tickCount>=nextReadyTick && target!=null
            && boss.distanceToSqr(target)<=1024
            && super.canUse();
    }
    @Override public void start(){
        hitThisAction=false;
        super.start();
    }
    @Override public void performTick(){
        if(!(boss.level() instanceof ServerLevel level))return;
        if(ticks<18 || ticks>30)return;
        LivingEntity target=boss.getTarget();
        if(target==null || !target.isAlive() || !boss.canAttack(target))return;
        boss.lookAt(target,30,30);
        if(hitThisAction)return;

        Vec3 delta=target.position().subtract(boss.position());
        double distance=delta.length();
        if(distance>2.0){
            // Preserve five-block rush steps without tunnelling through
            // terrain, loading arbitrary chunks or bypassing world border.
            Vec3 step=delta.normalize().scale(Math.min(5.0,distance-1.8));
            Vec3 destination=boss.position().add(step);
            BlockPos dest=BlockPos.containing(destination);
            if(level.hasChunkAt(dest)
                && level.getWorldBorder().isWithinBounds(dest)
                && level.noCollision(boss,boss.getBoundingBox().move(step))){
                boss.teleportTo(destination.x,destination.y,destination.z);
            }else{
                boss.getNavigation().moveTo(target,0.8);
            }
            return;
        }

        hitThisAction=true;
        if(target.hurt(boss.damageSources().mobAttack(boss),15f)
            && !target.isAlive())
            boss.heal(200f);
    }
    @Override public void stop(){
        nextReadyTick=boss.tickCount+60;
        super.stop();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.171")!=1:raise RuntimeError("CP9 v1.72 follows v1.71")
props.write_text(s.replace("mod_version=1.5.0-restored.171",
                           "mod_version=1.5.0-restored.172"),encoding="utf-8")
print("CP9 v1.72 fixed EnderRush repeated damage/health exploit with real 30tick 15-damage single-hit 200-heal-on-kill; no build")
