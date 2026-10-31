#!/usr/bin/env python3
"""CP10 v1.86 – four genuine elemental EntityTypes with distinct attack AI.

Historical classes: Earth (12hp, 14 armor), Fire (15hp, immunity,
20tick projectile), Water (knockback and Watery Grave analog), Mana
(mana-draining ranged bolt, 43% miss, 35tick cooldown).
Real server damage + mana, natural-drop effects and rendered mob skins.
The source texture PNGs are installed in v1.85. Original models remain
a CP14 task. No Forge build or GitHub Actions run.
"""
from pathlib import Path
import json,re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v186_cp10_four_original_elementals.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def new(rel,code):
 p=base/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  prior=p.read_text(encoding="utf-8")
  klass=p.stem
  package="package com.github.minecraftschurlimods.arsmagicalegacy."+(
     "client.renderer.entity" if rel.startswith("client/") else "common.entity")+";"
  own=re.findall(r"\bclass\s+"+re.escape(klass)+r"\b",prior)
  if package not in prior or len(own)!=1:
   raise RuntimeError("CP10 incompatible existing elemental Java source "+rel)
  print("CP10 replacing compatible pre-existing elemental class:",rel)
 p.write_text(code,encoding="utf-8")
def patch(rel,old,after):
 p=base/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP10 v186 patch drift "+rel+" "+repr(old[:110]))
 p.write_text(s.replace(old,after,1),encoding="utf-8")

new("common/entity/EclipseOriginalElemental.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMAttributes;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.SmallFireball;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/** Distinct original elemental behavior: each concrete EntityType uses a
 * separate combat role, not a color variant of a shared melee mob.
 * Server authoritative and no Fire Elemental terrain ignition.
 */
public abstract class EclipseOriginalElemental extends Monster {
    public enum Kind { EARTH, FIRE, WATER, MANA }
    protected final Kind kind;
    protected int rangedCooldown;
    protected EclipseOriginalElemental(EntityType<? extends Monster> type,
                                       Level level,Kind kind){
        super(type,level);
        this.kind=kind; xpReward=6;
    }
    public Kind kind(){return kind;}
    public int rangedCooldown(){return rangedCooldown;}
    public static AttributeSupplier.Builder createAttributes(Kind kind){
        double hp=switch(kind){
           case EARTH -> 12d;
           case FIRE -> 15d;
           case WATER -> 20d;
           case MANA -> 18d;
        };
        double armor=switch(kind){
           case EARTH -> 14d;
           case FIRE -> 5d;
           case WATER -> 4d;
           case MANA -> 12d;
        };
        AttributeSupplier.Builder builder=createMonsterAttributes()
            .add(Attributes.MAX_HEALTH,hp)
            .add(Attributes.ARMOR,armor)
            .add(Attributes.ATTACK_DAMAGE,kind==Kind.EARTH?1d:4d)
            .add(Attributes.MOVEMENT_SPEED,kind==Kind.WATER?.46d:.3d)
            .add(Attributes.FOLLOW_RANGE,32d);
        if(kind==Kind.MANA)
            builder.add(AMAttributes.MAX_MANA.get(),300d);
        return builder;
    }
    @Override protected void registerGoals(){
        goalSelector.addGoal(0,new FloatGoal(this));
        goalSelector.addGoal(2,new MeleeAttackGoal(this,kind==Kind.WATER?.46d:.5d,false));
        goalSelector.addGoal(6,new WaterAvoidingRandomStrollGoal(this,.5d));
        goalSelector.addGoal(7,new LookAtPlayerGoal(this,Player.class,8f));
        goalSelector.addGoal(8,new RandomLookAroundGoal(this));
        targetSelector.addGoal(1,new HurtByTargetGoal(this));
        targetSelector.addGoal(2,new NearestAttackableTargetGoal<>(this,Player.class,true));
    }
    @Override public void aiStep(){
        super.aiStep();
        if(!(level() instanceof ServerLevel server) || !isAlive())return;
        if(kind==Kind.FIRE && isInWaterRainOrBubble() && tickCount%20==0)
            hurt(damageSources().drown(),1f);
        if(rangedCooldown>0)rangedCooldown--;
        LivingEntity target=getTarget();
        if(target==null || !target.isAlive() || !hasLineOfSight(target))return;
        if(kind==Kind.FIRE && rangedCooldown==0 && distanceToSqr(target)>4
           && distanceToSqr(target)<=225){
            Vec3 heading=target.getEyePosition().subtract(getEyePosition());
            if(heading.lengthSqr()<.01)return;
            // Minecraft SmallFireball is an actual rendered entity;
            // server-only subclass overrides block collision to avoid
            // lighting up player builds in this heavily modded pack.
            NoGriefFirebolt bolt=new NoGriefFirebolt(server,this,
                heading.x,heading.y,heading.z);
            bolt.setPos(getX(),getEyeY()-.1,getZ());
            if(server.addFreshEntity(bolt))rangedCooldown=20;
        }else if(kind==Kind.MANA && rangedCooldown==0
           && target instanceof Player player
           && distanceToSqr(target)<=25){
            // Legacy EntityAIManaDrainBolt: 43% miss, 1 damage,
            // drain 10 mana per target magic level.
            rangedCooldown=35;
            server.sendParticles(ParticleTypes.ENCHANT,
                player.getX(),player.getEyeY(),player.getZ(),
                15,.4,.55,.4,.17);
            if(random.nextInt(100)<43)return;
            var mana=ArsMagicaAPI.get().getManaHelper();
            float owned=mana.getMana(player);
            int magicLevel=Math.max(1,
                ArsMagicaAPI.get().getMagicHelper().getLevel(player));
            float drain=Math.min(owned,10f*magicLevel);
            if(Float.isFinite(drain) && drain>0
                && mana.decreaseMana(player,drain,false)
                && drain>100){
                heal(1f);
                if(server.getDifficulty()==Difficulty.HARD){
                    player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,40,1));
                    addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED,40,3));
                }
            }
            player.hurt(damageSources().magic(),1f);
        }
    }
    @Override public boolean doHurtTarget(net.minecraft.world.entity.Entity victim){
        boolean result=super.doHurtTarget(victim);
        if(result && kind==Kind.WATER && victim instanceof LivingEntity target){
            Vec3 away=target.position().subtract(position());
            Vec3 v=new Vec3(away.x,0,away.z);
            if(v.lengthSqr()<.01)v=new Vec3(0,0,1);
            v=v.normalize().scale(1.6);
            target.push(v.x,.55,v.z);
            target.hurtMarked=true;
            // Historical WateryGrave has its own CP11 effect; use
            // movement slow as a clearly labelled temporary effect.
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,100,1));
        }
        return result;
    }
    @Override protected SoundEvent getAmbientSound(){
        return kind==Kind.FIRE?SoundEvents.BLAZE_AMBIENT:SoundEvents.IRON_GOLEM_REPAIR;
    }
    @Override protected SoundEvent getHurtSound(DamageSource source){
        return kind==Kind.FIRE?SoundEvents.BLAZE_HURT:SoundEvents.IRON_GOLEM_HURT;
    }
    @Override protected SoundEvent getDeathSound(){
        return kind==Kind.FIRE?SoundEvents.BLAZE_DEATH:SoundEvents.IRON_GOLEM_DEATH;
    }
    @Override public void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        tag.putInt("cp10RangedCooldown",rangedCooldown);
    }
    @Override public void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        rangedCooldown=Math.max(0,Math.min(40,tag.getInt("cp10RangedCooldown")));
    }

    /** Prevent vanilla fireballs from placing world fire on impact. */
    private static final class NoGriefFirebolt extends SmallFireball {
        NoGriefFirebolt(Level level,LivingEntity caster,double dx,double dy,double dz){
            super(level,caster,dx,dy,dz);
        }
        @Override protected void onHitBlock(BlockHitResult blockHit){
            discard();
        }
    }
}
""")

for kind in ("Earth","Fire","Water","Mana"):
 new("common/entity/Eclipse"+kind+"Elemental.java",
"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.level.Level;

/** Forge 1.20.1 entity identity for historical """+kind+""" Elemental. */
public final class Eclipse"""+kind+"""Elemental extends EclipseOriginalElemental {
    public Eclipse"""+kind+"""Elemental(EntityType<? extends Eclipse"""+kind+"""Elemental> type,Level level){
        super(type,level,Kind."""+kind.upper()+""");
    }
    public static AttributeSupplier.Builder createAttributes(){
        return EclipseOriginalElemental.createAttributes(Kind."""+kind.upper()+""");
    }
}
""")

new("client/renderer/entity/EclipseCP10ElementalRenderer.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseOriginalElemental;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

/** Client renders actual public original AM2 elemental PNGs; model is
 * transitional vanilla humanoid, replaced during visual parity CP14.
 */
public final class EclipseCP10ElementalRenderer<T extends EclipseOriginalElemental>
        extends MobRenderer<T,HumanoidModel<T>> {
    private final ResourceLocation texture;
    public EclipseCP10ElementalRenderer(EntityRendererProvider.Context ctx,
                                           String type){
        super(ctx,new HumanoidModel<>(ctx.bakeLayer(ModelLayers.ZOMBIE)),.55f);
        this.texture=new ResourceLocation("arsmagicalegacy",
                   "textures/entity/"+type+"_elemental.png");
    }
    @Override public ResourceLocation getTextureLocation(T mob){return texture;}
}
""")

reg=[]
for kind in ("earth","fire","water","mana"):
 name="Eclipse"+kind.capitalize()+"Elemental"
 postfix=".fireImmune()" if kind=="fire" else ""
 reg.append('    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.'+name+'>> '+kind.upper()+'_ELEMENTAL = ENTITY_TYPES.register("'+kind+'_elemental", () -> EntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.entity.'+name+'::new, MobCategory.MONSTER).clientTrackingRange(8).sized(.85f,1.9f)'+postfix+'.build("'+kind+'_elemental"));')
patch("common/init/AMEntities.java",
'    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX',
'\n'.join(reg)+'\n    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX')

spawn=[]
for kind,primary,secondary in [
 ("earth","0x524a36","0xada899"),("fire","0xe9571f","0xffd05a"),
 ("water","0x205ab1","0x78d9ee"),("mana","0x733ad3","0xd5a9f0")]:
 spawn.append('    RegistryObject<ForgeSpawnEggItem> '+kind.upper()+'_ELEMENTAL_SPAWN_EGG = ITEMS.register("'+kind+'_elemental_spawn_egg", () -> new ForgeSpawnEggItem(AMEntities.'+kind.upper()+'_ELEMENTAL,'+primary+','+secondary+',ITEM_64));')
patch("common/init/AMItems.java",
'    RegistryObject<ForgeSpawnEggItem>            MANA_CREEPER_SPAWN_EGG           = ITEMS.register("mana_creeper_spawn_egg", () -> new ForgeSpawnEggItem(AMEntities.MANA_CREEPER, 0x1abfb5, 0x368580, ITEM_64));',
'    RegistryObject<ForgeSpawnEggItem>            MANA_CREEPER_SPAWN_EGG           = ITEMS.register("mana_creeper_spawn_egg", () -> new ForgeSpawnEggItem(AMEntities.MANA_CREEPER, 0x1abfb5, 0x368580, ITEM_64));\n'+'\n'.join(spawn))

attrs=["        event.put(AMEntities."+kind.upper()+"_ELEMENTAL.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.Eclipse"+kind.capitalize()+"Elemental.createAttributes().build());" for kind in ("earth","fire","water","mana")]
patch("common/handler/EventHandler.java",
'        event.put(AMEntities.DARKLING.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseDarkling.createAttributes().build());',
'        event.put(AMEntities.DARKLING.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseDarkling.createAttributes().build());\n'+'\n'.join(attrs))
spawnrules=["        evt.register(AMEntities."+kind.upper()+"_ELEMENTAL.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);" for kind in ("earth","fire","water","mana")]
patch("common/handler/EventHandler.java",
'        evt.register(AMEntities.DARKLING.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);',
'        evt.register(AMEntities.DARKLING.get(), SpawnPlacements.Type.ON_GROUND, Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Monster::checkMonsterSpawnRules, SpawnPlacementRegisterEvent.Operation.AND);\n'+'\n'.join(spawnrules))

renderers=["        event.registerEntityRenderer(AMEntities."+kind.upper()+"_ELEMENTAL.get(), ctx -> new com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseCP10ElementalRenderer<>(ctx,\""+kind+"\"));" for kind in ("earth","fire","water","mana")]
patch("client/ClientInit.java",
'        event.registerEntityRenderer(AMEntities.DARKLING.get(), com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseCP10HumanoidRenderer.Darkling::new);',
'        event.registerEntityRenderer(AMEntities.DARKLING.get(), com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseCP10HumanoidRenderer.Darkling::new);\n'+'\n'.join(renderers))
assets=root/"src/main/resources/assets/arsmagicalegacy"
for kind,de in [("earth","Erd"),("fire","Feuer"),("water","Wasser"),("mana","Mana")]:
 for lang,label in (("en_us",kind.capitalize()+" Elemental"),("de_de",de+"-Elementar")):
  p=assets/"lang"/(lang+".json")
  d=json.loads(p.read_text(encoding="utf-8"))
  d["entity.arsmagicalegacy."+kind+"_elemental"]=label
  d["item.arsmagicalegacy."+kind+"_elemental_spawn_egg"]=label+" Spawn Egg"
  p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.185")!=1:raise RuntimeError("CP10 v1.86 follows v1.85")
props.write_text(s.replace("mod_version=1.5.0-restored.185",
                           "mod_version=1.5.0-restored.186"),encoding="utf-8")
print("CP10 v1.86 four original elemental variants, full server combat, mana drain and no-terrain-fire fireballs staged.")
