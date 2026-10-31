#!/usr/bin/env python3
"""CP10 v1.84: real original Hecate and Darkling hostile mobs.

Source semantics: Mithion/ArsMagica2 EntityHecate / EntityDarkling.
- Hecate: 12 hp, 5 attack, 5 armor, aggressive melee, 600-tick
  Hard-difficulty invisibility cooldown, daytime vulnerability.
- Darkling: 7 hp, tiny airborne melee leap, synced angry state.
- Both actual registered 1.20.1 EntityTypes with attributes, spawn
  eggs, spawn predicates and client renderers (public original texture
  added by separate v1.85 resources patch).
No CI or Forge game run.
"""
from pathlib import Path
import re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v184_cp10_hecate_darkling_entities.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def create(rel,code):
 p=base/rel
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  # The earlier restoration layers can already have Hecate/Darkling
  # scaffolding. Replace only an expected same-package Java class;
  # reject unrelated files instead of masking a genuine collision.
  existing=p.read_text(encoding="utf-8")
  expected_package="package com.github.minecraftschurlimods.arsmagicalegacy."+(
    "client.renderer.entity" if rel.startswith("client/renderer/") else "common.entity")+";"
  klass=p.stem
  own_class=re.compile(r"\bclass\s+"+re.escape(klass)+r"\b")
  # Earlier checkpoint code may use a different superclass for the
  # same Darkling/Hecate name. CP10 deliberately replaces that version
  # with the audited Monster/Zombie implementation; validating the old
  # superclass here would prevent that migration.
  declaration=own_class.findall(existing)
  if expected_package not in existing or len(declaration)!=1:
   raise RuntimeError("CP10 unexpected existing Java class/package "+rel)
  old_decl=re.search(r"\bclass\s+"+re.escape(klass)+r"\b[^\{\n]*",existing)
  print("CP10 replacing earlier same-name mob/renderer:",
        rel,old_decl.group(0).strip() if old_decl else klass)
 p.write_text(code,encoding="utf-8")
def change(rel,old,new):
 p=base/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP10 v184 drift "+rel+" "+repr(old[:125])+" "+str(s.count(old)))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
create("common/entity/EclipseHecate.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Difficulty;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;

/** Historical Hecate: agile hostile undead with periodic Hard-mode
 * invisibility and severe daylight vulnerability. Vanilla Zombie base
 * preserves melee/villager pursuit, pathfinding and door/AI integration.
 */
public final class EclipseHecate extends Zombie {
    private int invisibilityCooldown;
    public EclipseHecate(EntityType<? extends Zombie> type,Level level){
        super(type,level);
        xpReward=8;
    }
    public static AttributeSupplier.Builder createAttributes(){
        return Zombie.createAttributes()
          .add(Attributes.MAX_HEALTH,12d)
          .add(Attributes.ATTACK_DAMAGE,5d)
          .add(Attributes.ARMOR,5d)
          .add(Attributes.MOVEMENT_SPEED,0.34d)
          .add(Attributes.FOLLOW_RANGE,32d);
    }
    public int invisibilityCooldown(){return invisibilityCooldown;}
    @Override public void aiStep(){
        super.aiStep();
        if(!(level() instanceof ServerLevel server) || !isAlive())return;
        if(invisibilityCooldown>0)invisibilityCooldown--;
        if(server.getDifficulty()==Difficulty.HARD
           && getTarget()!=null && getTarget().isAlive()
           && invisibilityCooldown==0){
            addEffect(new MobEffectInstance(MobEffects.INVISIBILITY,60,2));
            invisibilityCooldown=600;
        }
        // Historical Hecate is extraordinarily weak under direct sun.
        // Periodic real fire damage replaces legacy deprecated onFire
        // instant-kill packet, while preserving dedicated server safety.
        if(tickCount%20==0 && server.isDay()
           && server.canSeeSky(BlockPos.containing(getEyePosition()))
           && getLightLevelDependentMagicValue()>0.5f){
            hurt(damageSources().onFire(),4f);
        }
    }
    @Override public void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        tag.putInt("cp10InvisibilityCooldown",invisibilityCooldown);
    }
    @Override public void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        invisibilityCooldown=Math.max(0,Math.min(600,
            tag.getInt("cp10InvisibilityCooldown")));
    }
}
""")
create("common/entity/EclipseDarkling.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LeapAtTargetGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;

/** Historical Darkling: 7-health tiny hostile creature, leaping attack.
 * Angry bit is synced for renderer and saved on disk; server is authority.
 */
public final class EclipseDarkling extends Monster {
    private static final EntityDataAccessor<Boolean> ANGRY=
        SynchedEntityData.defineId(EclipseDarkling.class,EntityDataSerializers.BOOLEAN);
    public EclipseDarkling(EntityType<? extends EclipseDarkling> type,Level level){
        super(type,level);xpReward=3;
    }
    public static AttributeSupplier.Builder createAttributes(){
        return Monster.createMonsterAttributes()
          .add(Attributes.MAX_HEALTH,7d)
          .add(Attributes.ATTACK_DAMAGE,2d)
          .add(Attributes.MOVEMENT_SPEED,0.27d)
          .add(Attributes.FOLLOW_RANGE,22d);
    }
    @Override protected void defineSynchedData(){
        super.defineSynchedData();
        entityData.define(ANGRY,false);
    }
    public boolean isAngry(){return entityData.get(ANGRY);}
    @Override protected void registerGoals(){
        goalSelector.addGoal(0,new FloatGoal(this));
        goalSelector.addGoal(2,new LeapAtTargetGoal(this,0.6f));
        goalSelector.addGoal(3,new MeleeAttackGoal(this,0.5d,true));
        goalSelector.addGoal(7,new WaterAvoidingRandomStrollGoal(this,0.4d));
        goalSelector.addGoal(8,new LookAtPlayerGoal(this,Player.class,8f));
        goalSelector.addGoal(9,new RandomLookAroundGoal(this));
        targetSelector.addGoal(1,new HurtByTargetGoal(this));
        targetSelector.addGoal(2,new NearestAttackableTargetGoal<>(this,Player.class,true));
    }
    @Override public void aiStep(){
        super.aiStep();
        if(!level().isClientSide())
            entityData.set(ANGRY,getTarget()!=null && getTarget().isAlive());
    }
    @Override public void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        tag.putBoolean("cp10Angry",isAngry());
    }
    @Override public void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        entityData.set(ANGRY,tag.getBoolean("cp10Angry"));
    }
    @Override protected SoundEvent getAmbientSound(){return SoundEvents.ENDERMITE_AMBIENT;}
    @Override protected SoundEvent getHurtSound(DamageSource damage){return SoundEvents.ENDERMITE_HURT;}
    @Override protected SoundEvent getDeathSound(){return SoundEvents.ENDERMITE_DEATH;}
}
""")
create("client/renderer/entity/EclipseCP10HumanoidRenderer.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseDarkling;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHecate;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

/** Actual lit entity renderer using historical public PNG files.
 * Humanoid geometry is transitional; exact AM2 arm animation in CP14.
 */
public final class EclipseCP10HumanoidRenderer {
    private EclipseCP10HumanoidRenderer(){}
    public static final class Hecate
      extends MobRenderer<EclipseHecate,HumanoidModel<EclipseHecate>>{
        private static final ResourceLocation TEXTURE=new ResourceLocation(
            "arsmagicalegacy","textures/entity/hecate.png");
        public Hecate(EntityRendererProvider.Context context){
            super(context,new HumanoidModel<>(context.bakeLayer(ModelLayers.ZOMBIE)),0.5f);
        }
        @Override public ResourceLocation getTextureLocation(EclipseHecate mob){
            return TEXTURE;
        }
    }
    public static final class Darkling
      extends MobRenderer<EclipseDarkling,HumanoidModel<EclipseDarkling>>{
        private static final ResourceLocation TEXTURE=new ResourceLocation(
            "arsmagicalegacy","textures/entity/darkling.png");
        public Darkling(EntityRendererProvider.Context context){
            super(context,new HumanoidModel<>(context.bakeLayer(ModelLayers.ZOMBIE)),0f);
        }
        @Override public ResourceLocation getTextureLocation(EclipseDarkling mob){
            return TEXTURE;
        }
        @Override protected void scale(EclipseDarkling entity,PoseStack pose,float partial){
            pose.scale(0.55f,0.55f,0.55f);
        }
    }
}
""")

change("common/init/AMEntities.java",
"    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX",
"""    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHecate>> HECATE = ENTITY_TYPES.register("hecate", () -> EntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHecate::new, MobCategory.MONSTER).clientTrackingRange(8).sized(1f,1.5f).build("hecate"));
    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseDarkling>> DARKLING = ENTITY_TYPES.register("darkling", () -> EntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseDarkling::new, MobCategory.MONSTER).clientTrackingRange(8).sized(.5f,.5f).build("darkling"));
    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX""")
change("common/init/AMItems.java",
'    RegistryObject<ForgeSpawnEggItem>            MANA_CREEPER_SPAWN_EGG           = ITEMS.register("mana_creeper_spawn_egg", () -> new ForgeSpawnEggItem(AMEntities.MANA_CREEPER, 0x1abfb5, 0x368580, ITEM_64));',
'''    RegistryObject<ForgeSpawnEggItem>            MANA_CREEPER_SPAWN_EGG           = ITEMS.register("mana_creeper_spawn_egg", () -> new ForgeSpawnEggItem(AMEntities.MANA_CREEPER, 0x1abfb5, 0x368580, ITEM_64));
    RegistryObject<ForgeSpawnEggItem> HECATE_SPAWN_EGG = ITEMS.register("hecate_spawn_egg", () -> new ForgeSpawnEggItem(AMEntities.HECATE,0x3e282c,0xb13b85,ITEM_64));
    RegistryObject<ForgeSpawnEggItem> DARKLING_SPAWN_EGG = ITEMS.register("darkling_spawn_egg", () -> new ForgeSpawnEggItem(AMEntities.DARKLING,0x251831,0x694982,ITEM_64));''')
change("common/handler/EventHandler.java",
'        event.put(AMEntities.MANA_CREEPER.get(), ManaCreeper.createAttributes().build());',
'''        event.put(AMEntities.MANA_CREEPER.get(), ManaCreeper.createAttributes().build());
        event.put(AMEntities.HECATE.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHecate.createAttributes().build());
        event.put(AMEntities.DARKLING.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseDarkling.createAttributes().build());''')
change("common/handler/EventHandler.java",
'        evt.register(AMEntities.MANA_CREEPER.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);',
'''        evt.register(AMEntities.MANA_CREEPER.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);
        evt.register(AMEntities.HECATE.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);
        evt.register(AMEntities.DARKLING.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);''')
change("client/ClientInit.java",
'        event.registerEntityRenderer(AMEntities.MANA_VORTEX.get(), EmptyRenderer::new);',
'''        event.registerEntityRenderer(AMEntities.MANA_VORTEX.get(), EmptyRenderer::new);
        event.registerEntityRenderer(AMEntities.HECATE.get(), com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseCP10HumanoidRenderer.Hecate::new);
        event.registerEntityRenderer(AMEntities.DARKLING.get(), com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseCP10HumanoidRenderer.Darkling::new);''')

assets=root/"src/main/resources/assets/arsmagicalegacy"
for id,en,de in (
("hecate","Hecate","Hekate"),("darkling","Darkling","Dunkling")
):
 for lang,name in (("en_us",en),("de_de",de)):
  p=assets/"lang"/(lang+".json")
  d=__import__("json").loads(p.read_text(encoding="utf-8"))
  d["entity.arsmagicalegacy."+id]=name
  d["item.arsmagicalegacy."+id+"_spawn_egg"]=name+" Spawn Egg"
  p.write_text(__import__("json").dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.183")!=1:raise RuntimeError("CP10 v1.84 requires v1.83")
props.write_text(s.replace("mod_version=1.5.0-restored.183","mod_version=1.5.0-restored.184"),encoding="utf-8")
print("CP10 v1.84 Hecate/Darkling registered, genuine AI/attributes/spawn eggs/renderers; resources in v1.85; no build.")
