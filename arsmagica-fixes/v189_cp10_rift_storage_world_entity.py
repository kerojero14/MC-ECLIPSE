#!/usr/bin/env python3
"""CP10 v1.89 – restore the original world Rift Storage entity.

Original EntityRiftStorage:
 - spawned by casting Rift on a block
 - 1200 tick visual portal, stationary/invulnerable
 - 1..3 storage levels according to spell POWER
 - right-click opens the interacting player's existing RiftHolder
 - sneak-right-click collapses portal after 20 ticks.
The actual 1.20.1 RiftHelper has an existing 54-slot Capability and
RiftMenu; this reuses it, preventing duplicate item storage and saves.
Special historical spawner-corruption ritual still CP12/CP15.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v189_cp10_rift_storage_world_entity.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def new(relative,code):
 p=src/relative;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP10 duplicate Rift "+relative)
 p.write_text(code,encoding="utf-8")
def change(relative,old,after):
 p=src/relative;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP10 Rift anchor changed "+relative+" "+repr(old[:110]))
 p.write_text(s.replace(old,after,1),encoding="utf-8")
new("common/entity/EclipseRiftStorage.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.rift.RiftMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.common.util.TranslationConstants;
import com.github.minecraftschurlimods.arsmagicalegacy.server.AMPermissions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraftforge.network.NetworkHooks;
import net.minecraftforge.server.permission.PermissionAPI;

/** Original transient Rift Storage anchor, not a second inventory.
 * Uses each interacting player's RiftHelper capability and existing
 * 1.20.1 RiftMenu, with strict 1..3 row and permission limits.
 */
public final class EclipseRiftStorage extends PathfinderMob {
    private static final EntityDataAccessor<Integer> ROWS=
      SynchedEntityData.defineId(EclipseRiftStorage.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> LIFETIME=
      SynchedEntityData.defineId(EclipseRiftStorage.class,EntityDataSerializers.INT);
    private int age;
    public EclipseRiftStorage(EntityType<? extends EclipseRiftStorage> type,Level level){
        super(type,level);
        setNoGravity(true);
        setNoAi(true);
    }
    public static AttributeSupplier.Builder createAttributes(){
        return createMobAttributes().add(Attributes.MAX_HEALTH,1d)
           .add(Attributes.MOVEMENT_SPEED,0d);
    }
    @Override protected void defineSynchedData(){
        super.defineSynchedData();
        entityData.define(ROWS,1);
        entityData.define(LIFETIME,1200);
    }
    public int storageRows(){return entityData.get(ROWS);}
    public int ticksToLive(){return entityData.get(LIFETIME);}
    public int elapsedTicks(){return age;}
    public void setStorageRows(int rows){
        entityData.set(ROWS,Math.max(1,Math.min(3,rows)));
    }
    @Override protected void registerGoals(){
        // Stationary transient portal: never acquire a mob target.
    }
    @Override public void tick(){
        super.tick();
        setDeltaMovement(0,0,0);
        if(level().isClientSide()){
            if(random.nextInt(3)==0)
                level().addParticle(ParticleTypes.PORTAL,getX()+
                    (random.nextDouble()-.5)*1.4,
                    getY()+random.nextDouble()*1.3,
                    getZ()+(random.nextDouble()-.5)*1.4,
                    0,.02,0);
            return;
        }
        if(++age>=entityData.get(LIFETIME))discard();
    }
    @Override public boolean hurt(DamageSource source,float amount){return false;}
    @Override protected InteractionResult mobInteract(Player player,InteractionHand hand){
        if(hand!=InteractionHand.MAIN_HAND)return InteractionResult.PASS;
        if(level().isClientSide())return InteractionResult.SUCCESS;
        if(!(player instanceof ServerPlayer sp))return InteractionResult.PASS;
        if(player.isShiftKeyDown()){
            entityData.set(LIFETIME,Math.min(ticksToLive(),age+20));
            return InteractionResult.CONSUME;
        }
        if(!ArsMagicaAPI.get().getRiftHelper().getRift(sp).isPresent())
            return InteractionResult.FAIL;
        int allowedSlots=Math.max(0,PermissionAPI.getPermission(sp,
            AMPermissions.MAX_RIFT_SIZE));
        int rows=Math.min(storageRows(),allowedSlots/9);
        if(rows<1)return InteractionResult.FAIL;
        // No cross-player container: accessing the same world portal
        // always opens the specific interacting player's RiftHolder.
        NetworkHooks.openScreen(sp,new SimpleMenuProvider(
           (window,inv,user)->RiftMenu.rift(window,inv,sp,rows),
            Component.translatable(TranslationConstants.RIFT_TITLE)),
            buf->{buf.writeUUID(sp.getUUID());buf.writeInt(rows);});
        return InteractionResult.CONSUME;
    }
    @Override public void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        tag.putInt("cp10RiftRows",storageRows());
        tag.putInt("cp10RiftLifetime",ticksToLive());
        tag.putInt("cp10RiftAge",age);
    }
    @Override public void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        setStorageRows(tag.getInt("cp10RiftRows"));
        entityData.set(LIFETIME,Math.max(1,
             Math.min(24000,tag.getInt("cp10RiftLifetime"))));
        age=Math.max(0,Math.min(24000,tag.getInt("cp10RiftAge")));
    }
}
""")

change("common/init/AMEntities.java",
'    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX',
'    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseRiftStorage>> RIFT_STORAGE = ENTITY_TYPES.register("rift_storage", () -> EntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseRiftStorage::new, MobCategory.MISC).clientTrackingRange(8).sized(1.5f,1.5f).build("rift_storage"));\n'
'    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX')
change("common/handler/EventHandler.java",
'        event.put(AMEntities.MANA_ELEMENTAL.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseManaElemental.createAttributes().build());',
'        event.put(AMEntities.MANA_ELEMENTAL.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseManaElemental.createAttributes().build());\n'
'        event.put(AMEntities.RIFT_STORAGE.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseRiftStorage.createAttributes().build());')
change("client/ClientInit.java",
'        event.registerEntityRenderer(AMEntities.MANA_ELEMENTAL.get(), ctx -> new com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseCP10ElementalRenderer<>(ctx,"mana"));',
'        event.registerEntityRenderer(AMEntities.MANA_ELEMENTAL.get(), ctx -> new com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseCP10ElementalRenderer<>(ctx,"mana"));\n'
'        event.registerEntityRenderer(AMEntities.RIFT_STORAGE.get(), EmptyRenderer::new);')
p=src/"common/spell/component/Rift.java";s=p.read_text(encoding="utf-8")
old="""    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster, @Nullable Entity directEntity, Level level, List<ISpellModifier> modifiers, BlockHitResult target, int index, int ticksUsed) {
        return SpellCastResult.EFFECT_FAILED;
    }"""
new="""    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster, @Nullable Entity directEntity, Level level, List<ISpellModifier> modifiers, BlockHitResult target, int index, int ticksUsed) {
        // Historical Rift is a real world portal on a block cast.
        // Server executes exactly once; client waits for spawn sync.
        if(level.isClientSide())return SpellCastResult.SUCCESS;
        if(!(level instanceof net.minecraft.server.level.ServerLevel server))
            return SpellCastResult.EFFECT_FAILED;
        var rift=com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities.RIFT_STORAGE.get().create(server);
        if(rift==null)return SpellCastResult.EFFECT_FAILED;
        int rows=Math.max(1,Math.min(3,Math.round(
            ArsMagicaAPI.get().getSpellHelper().getModifiedStat(1,
                SpellPartStats.POWER,modifiers,spell,caster,target,index))));
        rift.setStorageRows(rows);
        var position=net.minecraft.world.phys.Vec3.atCenterOf(
            target.getBlockPos().relative(target.getDirection()));
        var place=net.minecraft.core.BlockPos.containing(position);
        if(!server.hasChunkAt(place) || !server.getWorldBorder().isWithinBounds(place))
            return SpellCastResult.EFFECT_FAILED;
        rift.moveTo(position);
        if(!server.noCollision(rift,rift.getBoundingBox()))
            return SpellCastResult.EFFECT_FAILED;
        return server.addFreshEntity(rift)
            ? SpellCastResult.SUCCESS:SpellCastResult.EFFECT_FAILED;
    }"""
if s.count(old)!=1:raise RuntimeError("CP10 Rift.invoke BlockHitResult drift")
p.write_text(s.replace(old,new,1),encoding="utf-8")
# Reconcile entity registrations that may already exist in the upstream
# restoration overlay. Two identical field declarations break javac even
# though both individual patch scripts ran successfully.
registry=src/"common/init/AMEntities.java"
entity_source=registry.read_text(encoding="utf-8")
registry_ids=("hecate","darkling","earth_elemental","fire_elemental",
              "water_elemental","mana_elemental","rift_storage")
lines=entity_source.splitlines(keepends=True)
for registry_id in registry_ids:
    occurrences=[i for i,line in enumerate(lines)
                 if 'ENTITY_TYPES.register("'+registry_id+'"' in line
                 and not line.lstrip().startswith("//")]
    if not occurrences:
        raise RuntimeError("CP10 missing entity registry "+registry_id)
    if len(occurrences)>1:
        import re
        names=[]
        for index in occurrences:
            declaration=re.search(r"\b([A-Z][A-Z0-9_]*)\s*=\s*ENTITY_TYPES\.register",
                                  lines[index])
            if not declaration:
                raise RuntimeError("CP10 cannot reconcile registry "+registry_id+
                                   " line "+repr(lines[index][:150]))
            names.append(declaration.group(1))
        if len(set(names))!=1:
            raise RuntimeError("CP10 conflicting registry symbols "+registry_id+
                               " "+repr(names))
        # The newest registration is the audited CP10 implementation.
        for index in reversed(occurrences[:-1]):
            del lines[index]
        print("CP10 reconciled duplicate entity registry:",registry_id,
              "field",names[-1],"removed",len(occurrences)-1)
registry.write_text("".join(lines),encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.188")!=1:raise RuntimeError("CP10 v1.89 follows v1.88")
props.write_text(s.replace("mod_version=1.5.0-restored.188","mod_version=1.5.0-restored.189"),encoding="utf-8")
print("CP10 v1.89 genuine 1200tick world Rift Storage, owner-safe personal capability UI and block-cast spawning staged.")
