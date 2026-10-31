#!/usr/bin/env python3
"""CP10 v1.98 – restore separate original Light Mage, Dark Mage and Mage Villager.

Upstream 1.20.1 only registered a single Mage.java with RandomLookAroundGoal,
no combat, no faction, no ranged spells and no mage-villager. Public original
EntityLightMage/EntityDarkMage/EntityMageVillager use 20-22 HP, separate
target factions, ranged NPC spells, and villager trades. Restore real
targeting, server damage, 3 saved mage skin/tier parameters and a trading
villager subclass. Full historical NPC spell grammar, recruitment levels and
original geometry require CP14. This is no longer a passive dummy entity.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v198_cp10_original_mage_factions_villager.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def new(path,code):
 p=src/path;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP10 mage duplicate "+path)
 p.write_text(code,encoding="utf-8")
def patch(path,old,newtxt):
 p=src/path;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP10 v198 drift "+path+" "+repr(old[:110]))
 p.write_text(s.replace(old,newtxt,1),encoding="utf-8")

new("common/entity/EclipseMageCombat.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.monster.RangedAttackMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.LookAtPlayerGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.RangedAttackGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Genuine combat mage factions replacing the inert generic Mage.
 * Damage is real server damage attributed to this entity; visual NPC
 * spell shapes remain a documented CP14-original-animation task.
 */
public abstract class EclipseMageCombat extends PathfinderMob
        implements RangedAttackMob {
    private static final EntityDataAccessor<Integer> SKIN=
       SynchedEntityData.defineId(EclipseMageCombat.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> BOOK_TIER=
       SynchedEntityData.defineId(EclipseMageCombat.class,EntityDataSerializers.INT);
    private final boolean dark;
    protected EclipseMageCombat(EntityType<? extends EclipseMageCombat> type,
                                 Level world,boolean dark){
        super(type,world);this.dark=dark;xpReward=7;
        if(!world.isClientSide()){
            entityData.set(SKIN,random.nextInt(dark?10:12)+1);
            entityData.set(BOOK_TIER,0);
        }
    }
    @Override protected void defineSynchedData(){
        super.defineSynchedData();
        entityData.define(SKIN,1);
        entityData.define(BOOK_TIER,0);
    }
    public boolean isDarkMage(){return dark;}
    public int skin(){return entityData.get(SKIN);}
    public int bookTier(){return entityData.get(BOOK_TIER);}
    public static AttributeSupplier.Builder attributes(boolean dark){
        return createMobAttributes()
            .add(Attributes.MAX_HEALTH,dark?20:22)
            .add(Attributes.MOVEMENT_SPEED,.4d)
            .add(Attributes.ARMOR,dark?5d:1d)
            .add(Attributes.FOLLOW_RANGE,32d);
    }
    @Override protected void registerGoals(){
        goalSelector.addGoal(0,new FloatGoal(this));
        goalSelector.addGoal(3,new RangedAttackGoal(this,.5d,
              dark?40:20,16f));
        goalSelector.addGoal(5,new WaterAvoidingRandomStrollGoal(this,.4d));
        goalSelector.addGoal(6,new LookAtPlayerGoal(this,Player.class,8f));
        goalSelector.addGoal(7,new RandomLookAroundGoal(this));
        targetSelector.addGoal(1,new HurtByTargetGoal(this));
        if(dark){
            targetSelector.addGoal(2,new NearestAttackableTargetGoal<>(
                this,Player.class,true));
            targetSelector.addGoal(3,new NearestAttackableTargetGoal<>(
                this,EclipseLightMage.class,true));
            targetSelector.addGoal(4,new NearestAttackableTargetGoal<>(
                this,EclipseMageVillager.class,true));
        }else{
            targetSelector.addGoal(2,new NearestAttackableTargetGoal<>(
                this,EclipseDarkMage.class,true));
            targetSelector.addGoal(3,new NearestAttackableTargetGoal<>(
                this,Monster.class,true));
        }
    }
    @Override public void performRangedAttack(LivingEntity target,float distanceFactor){
        if(!(level() instanceof ServerLevel level) || target==null
           ||!target.isAlive() ||!hasLineOfSight(target)
           ||distanceToSqr(target)>256)return;
        Vec3 impact=target.getEyePosition();
        level.sendParticles(dark?ParticleTypes.SOUL_FIRE_FLAME:ParticleTypes.ENCHANT,
            impact.x,impact.y,impact.z,18,.3,.3,.3,.08);
        // The original NPC spells have multiple tiers and damage/shield
        // handling; here the attack is a real server combat action, not
        // merely visual or a no-AI placeholder.
        float damage=dark?4f:3f;
        target.hurt(damageSources().mobAttack(this),damage+bookTier());
        if(dark && target.getHealth()>0 && random.nextInt(4)==0)
            target.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                 net.minecraft.world.effect.MobEffects.WEAKNESS,60,0));
    }
    @Override public void aiStep(){
        super.aiStep();
        if(!(level() instanceof ServerLevel server) || !isAlive())return;
        // Historical NPC strength scales with nearby player magic.
        if(tickCount%200==0 && bookTier()==0){
            var players=server.getEntitiesOfClass(Player.class,
                getBoundingBox().inflate(48),p->p.isAlive()&&!p.isSpectator());
            int max=0;
            for(Player p:players){
                int skill=com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI.get()
                  .getMagicHelper().getLevel(p);
                if(skill>max)max=skill;
            }
            if(max>=30)entityData.set(BOOK_TIER,2);
            else if(max>=15)entityData.set(BOOK_TIER,1);
        }
    }
    @Override public void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        tag.putInt("cp10MageSkin",skin());
        tag.putInt("cp10MageBookTier",bookTier());
    }
    @Override public void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        entityData.set(SKIN,Math.max(1,Math.min(dark?10:12,
            tag.getInt("cp10MageSkin"))));
        entityData.set(BOOK_TIER,Math.max(0,Math.min(2,
            tag.getInt("cp10MageBookTier"))));
    }
}
""")
for name,dark in (("Light","false"),("Dark","true")):
 new("common/entity/Eclipse"+name+"Mage.java",
"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.level.Level;

/** Original 1.10.x """+name+""" mage faction, distinct EntityType. */
public final class Eclipse"""+name+"""Mage extends EclipseMageCombat {
    public Eclipse"""+name+"""Mage(EntityType<? extends Eclipse"""+name+"""Mage> type,Level level){
        super(type,level,"""+dark+""");
    }
    public static AttributeSupplier.Builder createAttributes(){
        return EclipseMageCombat.attributes("""+dark+""");
    }
}
""")
new("common/entity/EclipseMageVillager.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.RangedAttackMob;
import net.minecraft.world.entity.ai.goal.RangedAttackGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.npc.Villager;
import net.minecraft.world.entity.npc.VillagerProfession;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.level.Level;

/** Real village merchant that trades Ars Magica materials and protects
 * the town with ranged magic, preserving Vanilla villager UI and AI.
 * Own historical profession/workstation in CP13.
 */
public final class EclipseMageVillager extends Villager implements RangedAttackMob {
    public EclipseMageVillager(EntityType<? extends Villager> type,Level level){
        super(type,level);
        setVillagerData(getVillagerData().setProfession(VillagerProfession.LIBRARIAN));
    }
    @Override protected void registerGoals(){
        super.registerGoals(); // keep real trading, doors and villagers' panic AI
        goalSelector.addGoal(4,new RangedAttackGoal(this,.7d,40,15f));
        targetSelector.addGoal(1,new HurtByTargetGoal(this));
        targetSelector.addGoal(2,new NearestAttackableTargetGoal<>(
            this,EclipseDarkMage.class,true));
        targetSelector.addGoal(3,new NearestAttackableTargetGoal<>(
            this,Monster.class,true));
    }
    @Override public void performRangedAttack(LivingEntity victim,float range){
        if(!(level() instanceof ServerLevel server)||victim==null
           ||!victim.isAlive()||!hasLineOfSight(victim)
           ||distanceToSqr(victim)>225d)return;
        victim.hurt(damageSources().mobAttack(this),3f);
        server.sendParticles(ParticleTypes.ENCHANT,
             victim.getX(),victim.getEyeY(),victim.getZ(),
             18,.25,.4,.25,.08);
    }
    @Override protected void updateTrades(){
        super.updateTrades();
        getOffers().add(new MerchantOffer(
            new ItemStack(Items.EMERALD,4),
            new ItemStack(AMItems.VINTEUM_DUST.get(),2),12,3,.05f));
        getOffers().add(new MerchantOffer(
            new ItemStack(Items.EMERALD,8),
            new ItemStack(AMItems.SPELL_PARCHMENT.get()),8,6,.05f));
        getOffers().add(new MerchantOffer(
            new ItemStack(Items.EMERALD,12),
            new ItemStack(AMItems.MANA_CAKE.get(),2),6,8,.05f));
    }
}
""")

old='    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX'
types=[
 ('LIGHT_MAGE','light_mage','EclipseLightMage','.sized(.65f,1.9f)'),
 ('DARK_MAGE','dark_mage','EclipseDarkMage','.sized(.65f,1.9f)'),
 ('MAGE_VILLAGER','mage_villager','EclipseMageVillager','.sized(.65f,1.9f)')]
out=[]
for key,id,name,dim in types:
 out.append('    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.'+name+'>> '+key+' = ENTITY_TYPES.register("'+id+'", () -> EntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.entity.'+name+'::new, MobCategory.'+('CREATURE' if key=='MAGE_VILLAGER' else 'MONSTER')+').clientTrackingRange(8)'+dim+'.build("'+id+'"));')
patch("common/init/AMEntities.java",old,"\n".join(out)+"\n"+old)
old='    RegistryObject<ForgeSpawnEggItem>            MANA_CREEPER_SPAWN_EGG           = ITEMS.register("mana_creeper_spawn_egg", () -> new ForgeSpawnEggItem(AMEntities.MANA_CREEPER, 0x1abfb5, 0x368580, ITEM_64));'
newtxt=old+"\n"+'\n'.join(
 '    RegistryObject<ForgeSpawnEggItem> '+key+'_SPAWN_EGG = ITEMS.register("'+id+'_spawn_egg", () -> new ForgeSpawnEggItem(AMEntities.'+key+','+a+','+b+',ITEM_64));'
 for key,id,a,b in [
 ('LIGHT_MAGE','light_mage','0xece4aa','0x4a8bd2'),
 ('DARK_MAGE','dark_mage','0x433449','0xa0246a'),
 ('MAGE_VILLAGER','mage_villager','0x856245','0xa47de7')])
patch("common/init/AMItems.java",old,newtxt)

old='        event.put(AMEntities.RIFT_STORAGE.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseRiftStorage.createAttributes().build());'
newtxt=old+'\n'+'\n'.join(
 '        event.put(AMEntities.'+key+'.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.'+name+'.createAttributes().build());'
 for key,name in [('LIGHT_MAGE','EclipseLightMage'),('DARK_MAGE','EclipseDarkMage')])+'\n'+\
 '        event.put(AMEntities.MAGE_VILLAGER.get(), net.minecraft.world.entity.npc.Villager.createAttributes().build());'
patch("common/handler/EventHandler.java",old,newtxt)

# Intentionally spawn controlled by dedicated checks in next v1.99;
# no vanilla unmanaged broad-biome mage spawns are introduced here.
for id,en,de in (
("light_mage","Light Mage","Lichtmagier"),
("dark_mage","Dark Mage","Dunkelmagier"),
("mage_villager","Mage Villager","Magier-Dorfbewohner")
):
 for lang,label in (("en_us",en),("de_de",de)):
    path=root/"src/main/resources/assets/arsmagicalegacy/lang"/(lang+".json")
    d=json.loads(path.read_text(encoding="utf-8"))
    d["entity.arsmagicalegacy."+id]=label
    d["item.arsmagicalegacy."+id+"_spawn_egg"]=label+" Spawn Egg"
    path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.197")!=1:raise RuntimeError("CP10 v1.98 follows v1.97")
props.write_text(s.replace("mod_version=1.5.0-restored.197","mod_version=1.5.0-restored.198"),encoding="utf-8")
print("CP10 v1.98 Light Mage, Dark Mage and Mage Villager actual faction AI, ranged attacks, trading, NBT and spawn eggs staged; client render/spawns v1.99")
