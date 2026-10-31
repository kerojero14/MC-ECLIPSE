#!/usr/bin/env python3
"""CP9 v1.70 – 4 focused Forge GameTests for newly ported Guardian combat
actions. Tests are real Java GameTest source and are NOT executed here.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v170_cp9_boss_attack_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP9BossAttackGameTests.java"
path.parent.mkdir(parents=True,exist_ok=True)
if path.exists():raise RuntimeError("CP9 GameTest class already exists")
path.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.EclipseNatureShieldBashGoal;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.EclipseFireDiveGoal;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.ai.EclipseEnderProtectGoal;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP9BossAttackGameTests {
    private static final BlockPos B=new BlockPos(2,3,2);
    @GameTest(template="empty",batch="eclipse_cp9_boss_attack")
    public static void natureShieldBashActuallyKnocksAndDamages(GameTestHelper h){
        var boss=h.spawn(AMEntities.NATURE_GUARDIAN.get(),B);
        var target=h.spawn(EntityType.ZOMBIE,B.south(2));
        boss.setYRot(0);
        boss.setXRot(0);
        float hp=target.getHealth();
        new EclipseNatureShieldBashGoal(boss).perform();
        if(target.getHealth()>=hp || !target.hurtMarked ||
           target.getDeltaMovement().z<=0){
            h.fail("Nature Guardian Shield Bash must damage AND launch forward");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp9_boss_attack")
    public static void natureShieldBashCannotHitBehind(GameTestHelper h){
        var boss=h.spawn(AMEntities.NATURE_GUARDIAN.get(),B);
        var behind=h.spawn(EntityType.ZOMBIE,B.north(2));
        boss.setYRot(0);
        boss.setXRot(0);
        float hp=behind.getHealth();
        new EclipseNatureShieldBashGoal(boss).perform();
        if(behind.getHealth()<hp){
            h.fail("Directional Shield Bash hit an enemy behind boss");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp9_boss_attack")
    public static void fireDiveNovaIsRealDamage(GameTestHelper h){
        var boss=h.spawn(AMEntities.FIRE_GUARDIAN.get(),B);
        var victim=h.spawn(EntityType.ZOMBIE,B.south(2));
        float hp=victim.getHealth();
        new EclipseFireDiveGoal(boss).perform();
        if(victim.getHealth()>=hp || victim.getRemainingFireTicks()<=0){
            h.fail("Fire Dive nova must damage AND ignite a nearby enemy");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp9_boss_attack")
    public static void enderProtectDispelsHarmfulNotBeneficial(GameTestHelper h){
        var boss=h.spawn(AMEntities.ENDER_GUARDIAN.get(),B);
        boss.addEffect(new MobEffectInstance(MobEffects.POISON,200,0));
        boss.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,200,0));
        new EclipseEnderProtectGoal(boss).start();
        if(boss.hasEffect(MobEffects.POISON) ||
           !boss.hasEffect(MobEffects.MOVEMENT_SPEED)){
            h.fail("Ender Protect must dispel harmful effects without erasing buffs");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.169")!=1:raise RuntimeError("CP9 v1.70 follows v1.69")
props.write_text(s.replace("mod_version=1.5.0-restored.169",
                           "mod_version=1.5.0-restored.170"),encoding="utf-8")
print("CP9 v1.70 four real Boss Attack Forge GameTests DEFINED, 0 run")
