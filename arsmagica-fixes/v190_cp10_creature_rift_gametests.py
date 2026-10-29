#!/usr/bin/env python3
"""CP10 v1.90 – six first-pass Forge GameTests for seven restored mob types.
Java GameTest methods are defined, NOT executed, no production claims.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v190_cp10_creature_rift_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP10CreatureGameTests.java"
if p.exists():raise RuntimeError("CP10 creature test class collision")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseDarkling;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseOriginalElemental;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP10CreatureGameTests {
    private static final BlockPos B=new BlockPos(2,3,2);
    @GameTest(template="empty",batch="eclipse_cp10")
    public static void hecateHistoricalHealthAndAttack(GameTestHelper h){
        var mob=h.spawn(AMEntities.HECATE.get(),B);
        if(mob.getMaxHealth()!=12d
            ||mob.getAttributeValue(Attributes.ATTACK_DAMAGE)!=5d
            ||mob.getAttributeValue(Attributes.ARMOR)!=5d){
            h.fail("Hecate historical 12hp/5 melee/5 armor attributes drifted");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10")
    public static void darklingAngerSyncWhenAcquiringPlayer(GameTestHelper h){
        var mob=h.spawn(AMEntities.DARKLING.get(),B);
        var player=h.makeMockPlayer();
        player.moveTo(h.absolutePos(B.east(3)),0f,0f);
        mob.setTarget(player);
        mob.aiStep();
        if(!mob.isAngry()){
            h.fail("Darkling failed to synchronize original aggressive state");
            return;
        }
        mob.setTarget(null);
        mob.aiStep();
        if(mob.isAngry()){
            h.fail("Darkling remained angry after losing its target");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10")
    public static void earthElementalOriginalArmorAndKind(GameTestHelper h){
        var mob=h.spawn(AMEntities.EARTH_ELEMENTAL.get(),B);
        if(mob.kind()!=EclipseOriginalElemental.Kind.EARTH
            ||mob.getMaxHealth()!=12d
            ||mob.getAttributeValue(Attributes.ARMOR)!=14d){
            h.fail("Earth Elemental original 14 armor / 12 HP parity failed");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10")
    public static void fireElementalImmuneToIgnition(GameTestHelper h){
        var mob=h.spawn(AMEntities.FIRE_ELEMENTAL.get(),B);
        if(mob.kind()!=EclipseOriginalElemental.Kind.FIRE
            ||!mob.getType().fireImmune()){
            h.fail("Fire Elemental must be its own fire-immune EntityType");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10")
    public static void waterElementalHitSlowsAndKnocks(GameTestHelper h){
        var mob=h.spawn(AMEntities.WATER_ELEMENTAL.get(),B);
        var target=h.spawn(EntityType.ZOMBIE,B.east(1));
        mob.doHurtTarget(target);
        if(!target.hasEffect(MobEffects.MOVEMENT_SLOWDOWN)
            ||!target.hurtMarked){
            h.fail("Water Elemental hit missing movement slowdown/knockback");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp10")
    public static void riftStorageHasRealTimerAndThreeRows(GameTestHelper h){
        var portal=h.spawn(AMEntities.RIFT_STORAGE.get(),B);
        portal.setStorageRows(3);
        CompoundTag save=new CompoundTag();
        portal.saveWithoutId(save);
        if(portal.ticksToLive()!=1200 ||portal.storageRows()!=3
            ||save.getInt("cp10RiftRows")!=3
            ||save.getInt("cp10RiftLifetime")!=1200){
            h.fail("Original RiftStorage duration/rows NBT lost");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.189")!=1:raise RuntimeError("CP10 v1.90 follows v1.89")
p.write_text(s.replace("mod_version=1.5.0-restored.189","mod_version=1.5.0-restored.190"),encoding="utf-8")
print("CP10 v1.90 six Forge GameTests defined, none run")
