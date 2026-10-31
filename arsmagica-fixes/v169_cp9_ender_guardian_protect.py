#!/usr/bin/env python3
"""CP9 v1.69: restore missing Ender Guardian EntityAIProtect behavior.
Original Protect triggers after recent successful damage, spends its
action window extinguishing and dispelling harmful effects. Uses existing
LONG_CAST animation so this adds no unregistered animation or duplicate
boss. Server-owned and cooldown-limited. Source only.
"""
from pathlib import Path
import re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v169_cp9_ender_guardian_protect.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/entity/ai/EclipseEnderProtectGoal.java"
if p.exists():
    existing=p.read_text(encoding="utf-8")
    if ("package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai;"
            not in existing or not re.search(
                r"\\bclass\\s+EclipseEnderProtectGoal\\s+extends\\s+AbstractBossGoal\\s*<",existing)):
        raise RuntimeError("CP9 unexpected existing Ender Protect class")
    print("CP9 updating compatible existing Ender Protect goal")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.AbstractBoss;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EnderGuardian;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSounds;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectCategory;
import net.minecraft.world.effect.MobEffectInstance;
import java.util.ArrayList;

/** Historic EntityAIProtect: 35-tick protective action shortly after being
 * attacked; removes harmful potion effects and fire on start. This does
 * NOT grant an invented invulnerability period or heal boss for free.
 */
public final class EclipseEnderProtectGoal extends AbstractBossGoal<EnderGuardian> {
    private int nextReadyTick;
    public EclipseEnderProtectGoal(EnderGuardian boss){
        super(boss,AbstractBoss.Action.LONG_CAST,35,0);
    }
    @Override public boolean canUse(){
        return boss.tickCount>=nextReadyTick
            && boss.getTicksSinceLastSuccessfulHit()<=40
            && super.canUse();
    }
    @Override public void start(){
        super.start();
        if(!(boss.level() instanceof ServerLevel level))return;
        boss.clearFire();
        for(MobEffectInstance effect:new ArrayList<>(boss.getActiveEffects())){
            if(effect.getEffect().getCategory()==MobEffectCategory.HARMFUL)
                boss.removeEffect(effect.getEffect());
        }
        level.playSound(null,boss,AMSounds.ENDER_GUARDIAN_ROAR.get(),
            SoundSource.HOSTILE,1f,0.6f+boss.getRandom().nextFloat()*.5f);
        level.sendParticles(ParticleTypes.PORTAL,boss.getX(),boss.getY()+1.5,
            boss.getZ(),22,0.8,0.7,0.8,0.35);
    }
    @Override public void stop(){
        nextReadyTick=boss.tickCount+20;
        super.stop();
    }
}
""",encoding="utf-8")
def patch(relative,old,new):
 p=src/relative;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP9 Ender Protect drift "+relative+" "+repr(old[:80]))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
patch("common/entity/EnderGuardian.java",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.ShadowstepGoal;",
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.ShadowstepGoal;\n"
      "import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.EclipseEnderProtectGoal;")
patch("common/entity/EnderGuardian.java",
      "public class EnderGuardian extends AbstractBoss {",
      "public class EnderGuardian extends AbstractBoss {\n"
      "    private int lastSuccessfulHitTick=-100000;\n"
      "    public int getTicksSinceLastSuccessfulHit(){return tickCount-lastSuccessfulHitTick;}")
patch("common/entity/EnderGuardian.java",
      "        goalSelector.addGoal(1, new ShadowstepGoal(this));",
      "        goalSelector.addGoal(1, new ShadowstepGoal(this));\n"
      "        goalSelector.addGoal(1, new EclipseEnderProtectGoal(this));")
patch("common/entity/EnderGuardian.java",
      """        return super.hurt(pSource, pAmount);
    }

    @Override
    public void registerControllers""",
      """        boolean result=super.hurt(pSource,pAmount);
        if(result && !level().isClientSide())
            lastSuccessfulHitTick=tickCount;
        return result;
    }

    @Override
    public void registerControllers""")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.168")!=1:raise RuntimeError("CP9 v1.69 follows v1.68")
props.write_text(s.replace("mod_version=1.5.0-restored.168","mod_version=1.5.0-restored.169"),encoding="utf-8")
print("CP9 v1.69 historical Ender Protect/Dispel defensive AI staged; no Forge compile")
