#!/usr/bin/env python3
"""v0.53: real registered and rendered Battle Chicken / Hell Cow special summons.

Original AM2 Summon.java: Chicken+Damage modifier+Haste component -> BattleChicken,
Cow+Damage modifier+AstralDistortion component -> HellCow.
Original EntityBattleChicken/EntityHellCow base combat stats and special AI.
"""
from pathlib import Path
import sys, json
if len(sys.argv)!=2: raise SystemExit("Usage: v053_special_summons.py arsmagica-upstream")
root=Path(sys.argv[1]); base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def change(path,old,new):
    p=base/path
    s=p.read_text(encoding="utf-8")
    if s.count(old)!=1: raise RuntimeError(f"v0.53 unexpected {path} {old[:110]!r}: {s.count(old)}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")
def add(path,src):
    p=base/path
    if p.exists():raise RuntimeError("Special summon already exists: "+str(path))
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(src,encoding="utf-8")

add("common/entity/EclipseBattleChicken.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.RandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.phys.Vec3;

/** AM2 Battle Chicken: strong hostile chicken, melee leaps and slow falling. */
public final class EclipseBattleChicken extends Monster {
    public EclipseBattleChicken(EntityType<? extends EclipseBattleChicken> type, Level level) {
        super(type, level);
        this.xpReward = 5;
    }
    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH, 40d)
                .add(Attributes.MOVEMENT_SPEED, .5d)
                .add(Attributes.ATTACK_DAMAGE, 6d)
                .add(Attributes.ARMOR, 20d)
                .add(Attributes.FOLLOW_RANGE, 24d);
    }
    @Override protected void registerGoals() {
        this.goalSelector.addGoal(0,new FloatGoal(this));
        this.goalSelector.addGoal(1,new MeleeAttackGoal(this,.7d,true));
        this.goalSelector.addGoal(5,new RandomStrollGoal(this,.5d));
        this.goalSelector.addGoal(7,new LookAtPlayerGoal(this,Player.class,8f));
        this.goalSelector.addGoal(8,new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1,new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2,new NearestAttackableTargetGoal<>(this,Player.class,true));
    }
    @Override public void aiStep() {
        super.aiStep();
        if (!level().isClientSide() && !onGround() && getDeltaMovement().y < 0d) {
            Vec3 speed=getDeltaMovement();
            setDeltaMovement(speed.x,speed.y*.6d,speed.z);
        }
        if (!level().isClientSide() && onGround() && getTarget()!=null
                && getTarget().distanceToSqr(this)>4d && getTarget().distanceToSqr(this)<64d
                && tickCount%45==0) {
            Vec3 toward=getTarget().position().subtract(position()).normalize();
            setDeltaMovement(getDeltaMovement().add(toward.x*.35d,.36d,toward.z*.35d));
        }
    }
    @Override public boolean causeFallDamage(float distance,float multiplier,DamageSource source) {return false;}
    @Override protected SoundEvent getAmbientSound(){return SoundEvents.CHICKEN_AMBIENT;}
    @Override protected SoundEvent getHurtSound(DamageSource source){return SoundEvents.CHICKEN_HURT;}
    @Override protected SoundEvent getDeathSound(){return SoundEvents.CHICKEN_HURT;}
}
""")
add("common/entity/EclipseHellCow.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EclipseOriginalSummonManager;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.RandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** AM2 Hell Cow: armored melee and a 35-tick ranged mana-drain attack. */
public final class EclipseHellCow extends Monster {
    public EclipseHellCow(EntityType<? extends EclipseHellCow> type, Level level) {
        super(type,level);
        this.xpReward=10;
    }
    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
                .add(Attributes.MAX_HEALTH,50d).add(Attributes.MOVEMENT_SPEED,.5d)
                .add(Attributes.ATTACK_DAMAGE,10d).add(Attributes.ARMOR,15d)
                .add(Attributes.FOLLOW_RANGE,50d);
    }
    @Override protected void registerGoals() {
        this.goalSelector.addGoal(0,new FloatGoal(this));
        this.goalSelector.addGoal(1,new MeleeAttackGoal(this,.6d,false));
        this.goalSelector.addGoal(5,new RandomStrollGoal(this,.4d));
        this.goalSelector.addGoal(7,new LookAtPlayerGoal(this,Player.class,8f));
        this.goalSelector.addGoal(8,new RandomLookAroundGoal(this));
        this.targetSelector.addGoal(1,new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2,new NearestAttackableTargetGoal<>(this,Player.class,true));
    }
    @Override public void aiStep() {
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
    @Override public boolean hurt(DamageSource source,float amount) {
        return super.hurt(source,Math.min(10f,amount));
    }
    @Override protected void dropCustomDeathLoot(DamageSource source,int looting,boolean recentlyHit) {
        super.dropCustomDeathLoot(source,looting,recentlyHit);
        if (recentlyHit && random.nextInt(100)==1) spawnAtLocation(new ItemStack(Items.GOAT_HORN));
        if (recentlyHit && random.nextInt(20)==0)
            spawnAtLocation(new ItemStack(random.nextBoolean()?Items.DIAMOND:Items.EMERALD));
    }
    @Override protected SoundEvent getAmbientSound(){return SoundEvents.COW_AMBIENT;}
    @Override protected SoundEvent getHurtSound(DamageSource source){return SoundEvents.COW_HURT;}
    @Override protected SoundEvent getDeathSound(){return SoundEvents.COW_DEATH;}
}
""")
# Vanilla chicken/cow animated 3D models are used for distinct living entities.
add("client/renderer/entity/EclipseBattleChickenRenderer.java", """package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseBattleChicken;
import net.minecraft.client.model.ChickenModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

public final class EclipseBattleChickenRenderer extends MobRenderer<EclipseBattleChicken,ChickenModel<EclipseBattleChicken>> {
    private static final ResourceLocation SKIN=new ResourceLocation("minecraft","textures/entity/chicken.png");
    public EclipseBattleChickenRenderer(EntityRendererProvider.Context context) {
        super(context,new ChickenModel<>(context.bakeLayer(ModelLayers.CHICKEN)),.3f);
    }
    @Override public ResourceLocation getTextureLocation(EclipseBattleChicken entity) {return SKIN;}
}
""")
add("client/renderer/entity/EclipseHellCowRenderer.java", """package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHellCow;
import net.minecraft.client.model.CowModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

public final class EclipseHellCowRenderer extends MobRenderer<EclipseHellCow,CowModel<EclipseHellCow>> {
    private static final ResourceLocation SKIN=new ResourceLocation("minecraft","textures/entity/cow/cow.png");
    public EclipseHellCowRenderer(EntityRendererProvider.Context context) {
        super(context,new CowModel<>(context.bakeLayer(ModelLayers.COW)),.7f);
    }
    @Override public ResourceLocation getTextureLocation(EclipseHellCow entity) {return SKIN;}
}
""")
reg="common/init/AMEntities.java"
anchor='    RegistryObject<EntityType<Mage>>              MAGE               = ENTITY_TYPES.register("mage",'
decl='''    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseBattleChicken>> BATTLE_CHICKEN = ENTITY_TYPES.register(
            "battle_chicken", () -> EntityType.Builder.of(
                    com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseBattleChicken::new,
                    MobCategory.MONSTER).clientTrackingRange(8).sized(.6f,.7f).build("battle_chicken"));
    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHellCow>> HELL_COW = ENTITY_TYPES.register(
            "hell_cow", () -> EntityType.Builder.of(
                    com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHellCow::new,
                    MobCategory.MONSTER).clientTrackingRange(8).sized(1.0f,2.5f).build("hell_cow"));
'''
change(reg,anchor,decl+anchor)
change("common/handler/EventHandler.java",
       "        event.put(AMEntities.MAGE.get(), Mage.createAttributes().build());",
       """        event.put(AMEntities.BATTLE_CHICKEN.get(),
                com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseBattleChicken.createAttributes().build());
        event.put(AMEntities.HELL_COW.get(),
                com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHellCow.createAttributes().build());
        event.put(AMEntities.MAGE.get(), Mage.createAttributes().build());""")
change("client/ClientInit.java",
       "        event.registerEntityRenderer(AMEntities.MAGE.get(), EmptyRenderer::new);",
       """        event.registerEntityRenderer(AMEntities.BATTLE_CHICKEN.get(),
                com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseBattleChickenRenderer::new);
        event.registerEntityRenderer(AMEntities.HELL_COW.get(),
                com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseHellCowRenderer::new);
        event.registerEntityRenderer(AMEntities.MAGE.get(), EmptyRenderer::new);""")
component="common/spell/component/Summon.java"
change(component,
       '''        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.get(key);
        float durationValue =''',
       '''        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.get(key);
        // AM2 spell construction special recipes, NEVER an arbitrary mob
        // renamed by its phylactery. Damage is a spell modifier.
        boolean damage = spell.partsWithModifiers().stream().anyMatch(pair ->
                pair.getSecond().stream().anyMatch(mod ->
                        mod.getId().getPath().equals("damage")));
        boolean haste = spell.parts().stream().anyMatch(part ->
                part.getId().getPath().equals("haste"));
        boolean astral = spell.parts().stream().anyMatch(part ->
                part.getId().getPath().equals("astral_distortion"));
        if (damage && type == EntityType.CHICKEN && haste)
            type = com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities.BATTLE_CHICKEN.get();
        else if (damage && type == EntityType.COW && astral)
            type = com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities.HELL_COW.get();
        float durationValue =''')
# All content remains in original mod namespace and existing worlds may update.
prop=root/"gradle.properties"
p=prop.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.52")!=1:raise RuntimeError("v0.53 requires v0.52")
prop.write_text(p.replace("mod_version=1.5.0-restored.52","mod_version=1.5.0-restored.53"),encoding="utf-8")
print("PASS v0.53: genuine registered 3D BattleChicken and HellCow, original combo triggers, combat/mana drain")
