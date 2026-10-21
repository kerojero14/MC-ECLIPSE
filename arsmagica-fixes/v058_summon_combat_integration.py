#!/usr/bin/env python3
"""v0.58 CP3: integrate historical special-summon combat onto the v0.57 Flicker/Keystone chain.

Historic references:
Mithion/ArsMagica2 EntityHellCow: EntityAIManaDrainBolt(this,.5f,35,2,0)
and EntityAIManaDrainBolt:
  attack only within 5 blocks after 20 visible ticks, cooldown 35,
  43% chance to miss (10% under Speed), two indirect-magic damage,
  manaDrainedPerCasterLevel=0 (i.e. no mana drained on Hell Cow).
The earlier instant-hit 16-block 20-mana attack was not historically accurate.
Preserve registrations, summoning recipes, v0.54 gateways, v0.55 Flicker and v0.57 inventory mechanics.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v058_summon_combat_integration.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def one(path,old,new):
    p=src/path
    s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:
        raise RuntimeError(f"v0.58 source mismatch {path}, count={s.count(old)}: {old[:130]!r}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")

cow="common/entity/EclipseHellCow.java"
one(cow,"import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;\n","")
one(cow,"import net.minecraft.sounds.SoundEvent;","import net.minecraft.core.particles.ParticleTypes;\nimport net.minecraft.server.level.ServerLevel;\nimport net.minecraft.world.effect.MobEffects;\nimport net.minecraft.sounds.SoundEvent;")
one(cow,"""    @Override public void aiStep() {
        super.aiStep();
        if (level().isClientSide() || tickCount%35!=0) return;
        LivingEntity target=getTarget();
        if (!(target instanceof Player) || !target.isAlive() || distanceToSqr(target)>256d
                || !hasLineOfSight(target)
                || getPersistentData().getBoolean(EclipseOriginalSummonManager.PLAYER_FACTION_KEY))
            return;
        var helper=ArsMagicaAPI.get().getManaHelper();
        float available=helper.getMana(target);
        if (available>0f) helper.decreaseMana(target,Math.min(20f,available),true);
        target.hurt(level().damageSources().magic(),2f);
    }
""","""    // Original AM2 EntityAIManaDrainBolt(0.5f,35,2,0): 20 visible ticks
    // in five blocks, a 35-tick cooldown and a 43 percent miss rate.
    // The final constructor parameter is *zero*: historically this Hell Cow
    // bolt does not actually subtract any mana, despite its AI class name.
    private int visibleTicks;
    private int rangedCooldown;

    @Override public void aiStep() {
        super.aiStep();
        if (!(level() instanceof ServerLevel server)) return;
        if (rangedCooldown>0) --rangedCooldown;
        LivingEntity target=getTarget();
        if (target==null || !target.isAlive() || !canAttack(target)) {
            visibleTicks=0;
            return;
        }
        boolean visible=hasLineOfSight(target);
        visibleTicks=visible ? Math.min(20,visibleTicks+1) : 0;
        if (distanceToSqr(target)>25d || visibleTicks<20) {
            getNavigation().moveTo(target,.5d);
            return;
        }
        getNavigation().stop();
        getLookControl().setLookAt(target,30f,30f);
        if (rangedCooldown!=0) return;
        rangedCooldown=35;
        boolean missed=random.nextInt(100) <
                (hasEffect(MobEffects.MOVEMENT_SPEED) ? 10 : 43);
        net.minecraft.world.phys.Vec3 start=getEyePosition();
        net.minecraft.world.phys.Vec3 end=target.getEyePosition();
        if (missed) end=end.add(random.nextDouble()-.5d,
                random.nextDouble()-.5d,random.nextDouble()-.5d);
        net.minecraft.world.phys.Vec3 step=end.subtract(start);
        for(int i=1;i<=12;i++) {
            net.minecraft.world.phys.Vec3 at=start.add(step.scale(i/12d));
            server.sendParticles(ParticleTypes.ELECTRIC_SPARK,at.x,at.y,at.z,
                    1,0d,0d,0d,0d);
        }
        level().playSound(null,getX(),getY(),getZ(),
                SoundEvents.BLAZE_SHOOT,getSoundSource(),.6f,1.2f);
        if (!missed) {
            target.hurt(level().damageSources().indirectMagic(this,this),2f);
        }
    }

    /** Friendly summoned creatures cannot attack the summoner,
     * peaceful mobs or players; enemy Hell Cows remain hostile. */
    @Override public boolean canAttack(LivingEntity target) {
        if (getPersistentData().getBoolean(EclipseOriginalSummonManager.PLAYER_FACTION_KEY)) {
            if (!(target instanceof Monster)) return false;
            if (getPersistentData().hasUUID(EclipseOriginalSummonManager.OWNER_KEY)
                    && target.getPersistentData().hasUUID(EclipseOriginalSummonManager.OWNER_KEY)
                    && getPersistentData().getUUID(EclipseOriginalSummonManager.OWNER_KEY).equals(
                            target.getPersistentData().getUUID(EclipseOriginalSummonManager.OWNER_KEY)))
                return false;
        }
        return super.canAttack(target);
    }
""")
chicken="common/entity/EclipseBattleChicken.java"
one(chicken,"import net.minecraft.sounds.SoundEvent;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EclipseOriginalSummonManager;\nimport net.minecraft.sounds.SoundEvent;")
one(chicken,"    @Override public boolean causeFallDamage(float distance,float multiplier,DamageSource source) {return false;}",
"""    /** Original AM2 faction: player-owned Battle Chickens defend their
     * summoner against hostile mobs and do not target fellow summons. */
    @Override public boolean canAttack(net.minecraft.world.entity.LivingEntity target) {
        if (getPersistentData().getBoolean(EclipseOriginalSummonManager.PLAYER_FACTION_KEY)) {
            if (!(target instanceof Monster)) return false;
            if (getPersistentData().hasUUID(EclipseOriginalSummonManager.OWNER_KEY)
                    && target.getPersistentData().hasUUID(EclipseOriginalSummonManager.OWNER_KEY)
                    && getPersistentData().getUUID(EclipseOriginalSummonManager.OWNER_KEY).equals(
                            target.getPersistentData().getUUID(EclipseOriginalSummonManager.OWNER_KEY)))
                return false;
        }
        return super.canAttack(target);
    }
    @Override public boolean causeFallDamage(float distance,float multiplier,DamageSource source) {return false;}""")
# Combat target acquisition was missing in v0.53.1: the two monsters
# still targeted only players, so friendly summons never defended their owner
# against hostiles. Keep vanilla targets for wild cows/chickens and actively
# select hostiles for PLAYER_FACTION summons, excluding their own allies.
for creature in (cow,chicken):
    one(creature,
        "        this.targetSelector.addGoal(2,new NearestAttackableTargetGoal<>(this,Player.class,true));",
        """        this.targetSelector.addGoal(2,new NearestAttackableTargetGoal<>(this,Player.class,true,
                candidate -> !getPersistentData().getBoolean(EclipseOriginalSummonManager.PLAYER_FACTION_KEY)));
        this.targetSelector.addGoal(3,new NearestAttackableTargetGoal<>(this,Monster.class,true,
                candidate -> getPersistentData().getBoolean(EclipseOriginalSummonManager.PLAYER_FACTION_KEY)
                        && canAttack(candidate)));""")

# The original mob type IDs, combination predicates and renderer registrations
# must be preserved. The patch is additive to the functional v0.53 build.
entity=(src/"common/init/AMEntities.java").read_text(encoding="utf-8")
summon=(src/"common/spell/component/Summon.java").read_text(encoding="utf-8")
assert "BATTLE_CHICKEN = ENTITY_TYPES.register(" in entity
assert "HELL_COW = ENTITY_TYPES.register(" in entity
assert "damage && type == EntityType.CHICKEN && haste" in summon
assert "damage && type == EntityType.COW && astral" in summon
# GameTests are run by the Forge gametest server on acceptance runs,
# and compiled in the test source set by the client diagnostics workflow.
target=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseSpecialSummonGameTest.java"
if target.exists(): raise RuntimeError("Test file collision")
target.parent.mkdir(parents=True,exist_ok=True)
target.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseBattleChicken;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHellCow;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** In-world tests: actually spawn the special entities and validate
 * their registered attributes and 1.7.10 combat protection mechanics.
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseSpecialSummonGameTest {
    @GameTest(template="empty")
    public static void battleChickenSpawnAndStats(GameTestHelper helper) {
        EclipseBattleChicken chicken=helper.spawn(AMEntities.BATTLE_CHICKEN.get(),
                new BlockPos(1,2,1));
        if(Math.abs(chicken.getMaxHealth()-40f)>.01f ||
                Math.abs(chicken.getAttributeValue(Attributes.ARMOR)-20d)>.01d)
            helper.fail("Battle Chicken must have original 40 health / 20 armor");
        else helper.succeed();
    }

    @GameTest(template="empty")
    public static void hellCowSpawnAndStats(GameTestHelper helper) {
        EclipseHellCow cow=helper.spawn(AMEntities.HELL_COW.get(),
                new BlockPos(1,2,1));
        if(Math.abs(cow.getMaxHealth()-50f)>.01f ||
                Math.abs(cow.getAttributeValue(Attributes.ARMOR)-15d)>.01d ||
                Math.abs(cow.getAttributeValue(Attributes.ATTACK_DAMAGE)-10d)>.01d)
            helper.fail("Hell Cow must have original 50 health / 15 armor / 10 melee");
        else helper.succeed();
    }
}
""",encoding="utf-8")
# Supplement the spawn stat checks with an executable faction combat gate.
test_source=target.read_text(encoding="utf-8")
if not test_source.endswith("}\n"):
    raise RuntimeError("GameTest append marker missing")
test_source=test_source[:-2]+"""
    @GameTest(template="empty")
    public static void playerFactionCombatTargets(GameTestHelper helper) {
        var level=helper.getLevel();
        var chicken=AMEntities.BATTLE_CHICKEN.get().create(level);
        var cow=AMEntities.HELL_COW.get().create(level);
        var player=helper.makeMockPlayer();
        var hostile=net.minecraft.world.entity.EntityType.ZOMBIE.create(level);
        if (chicken==null || cow==null || hostile==null) {
            helper.fail("Special summon or hostile entity missing");return;
        }
        chicken.getPersistentData().putBoolean(
            com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EclipseOriginalSummonManager.PLAYER_FACTION_KEY,true);
        cow.getPersistentData().putBoolean(
            com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EclipseOriginalSummonManager.PLAYER_FACTION_KEY,true);
        if(chicken.canAttack(player) || cow.canAttack(player)
                || !chicken.canAttack(hostile) || !cow.canAttack(hostile)){
            helper.fail("Player summons must protect players and attack hostile monsters");return;
        }
        helper.succeed();
    }
}
"""
target.write_text(test_source,encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.57")!=1:
    raise RuntimeError("v0.58 requires the complete v0.57 baseline")
props.write_text(s.replace("mod_version=1.5.0-restored.57",
    "mod_version=1.5.0-restored.58"),encoding="utf-8")
print("PASS v0.58: 0-mana-drain Hell Cow bolt, range/visibility/cooldown/miss restored; friendly summon hostile targeting; 3 runnable GameTests")
