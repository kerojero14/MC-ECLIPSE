#!/usr/bin/env python3
"""CP6 v1.14: original Lure 5%/tick, redstone, 20 power, real Flicker,
weighted affinities, and capture by actual empty jars in side inventories.

Temporary Bat-derived renderer/AI is flagged as visual port work, not 1:1.
All state changes are server-side and backed by Forge registries/NBT.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit(
    "Usage: v114_cp6_lure_flicker_capture.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
entity=base/"common/entity/EclipseFlickerEntity.java"
attrs=base/"common/entity/EclipseFlickerAttributes.java"
renderer=base/"client/EclipseFlickerRenderRegistration.java"
init=base/"common/init/AMEntities.java"
lure=base/"common/block/flicker/FlickerLureBlockEntity.java"
block=base/"common/block/flicker/FlickerBlock.java"
def unique(p,old,new):
    v=p.read_text(encoding="utf-8")
    if v.count(old)!=1:raise RuntimeError(f"v1.14 source drift {p}: {v.count(old)} {old[:95]!r}")
    p.write_text(v.replace(old,new,1),encoding="utf-8")
for p in (entity,attrs,renderer):
    if p.exists():raise RuntimeError("v1.14 refuses to replace "+str(p))
    p.parent.mkdir(parents=True,exist_ok=True)

entity.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ambient.Bat;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Server-capturable Flicker with original weighted elemental identity.
 * Bat navigation/rendering is an explicitly temporary 1.20.1 visual port.
 */
public final class EclipseFlickerEntity extends Bat {
    private static final EntityDataAccessor<Integer> AFFINITY_ID =
        SynchedEntityData.defineId(EclipseFlickerEntity.class, EntityDataSerializers.INT);
    public EclipseFlickerEntity(EntityType<? extends Bat> type, Level level){
        super(type,level);
    }
    @Override protected void defineSynchedData(){
        super.defineSynchedData();
        entityData.define(AFFINITY_ID,1);
    }
    public String getFlickerAffinity(){
        int i=entityData.get(AFFINITY_ID);
        return i>=1&&i<EclipseFlickerJarItem.AFFINITIES.length
            ? EclipseFlickerJarItem.AFFINITIES[i] : "air";
    }
    public void setFlickerAffinity(String affinity){
        for(int i=1;i<EclipseFlickerJarItem.AFFINITIES.length;i++){
            if(EclipseFlickerJarItem.AFFINITIES[i].equals(affinity)){
                entityData.set(AFFINITY_ID,i);return;
            }
        }
    }
    @Override protected void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        tag.putString("eclipse_flicker_affinity",getFlickerAffinity());
    }
    @Override protected void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        setFlickerAffinity(tag.getString("eclipse_flicker_affinity"));
    }
    /** Historical right-click: a real empty jar captures this actual entity. */
    @Override public InteractionResult mobInteract(Player player,InteractionHand hand){
        ItemStack held=player.getItemInHand(hand);
        if(!EclipseFlickerJarItem.isJar(held) || EclipseFlickerJarItem.isFilled(held))
            return super.mobInteract(player,hand);
        if(!level().isClientSide){
            ItemStack filled=held.copy();filled.setCount(1);
            if(!EclipseFlickerJarItem.fill(filled,getFlickerAffinity()))return InteractionResult.FAIL;
            if(!player.getAbilities().instabuild)held.shrink(1);
            if(!player.addItem(filled))player.drop(filled,false);
            discard();
        }
        return InteractionResult.sidedSuccess(level().isClientSide);
    }
}
""",encoding="utf-8")
attrs.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.world.entity.ambient.Bat;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid="arsmagicalegacy",bus=Mod.EventBusSubscriber.Bus.MOD)
public final class EclipseFlickerAttributes {
    private EclipseFlickerAttributes(){}
    @SubscribeEvent public static void register(EntityAttributeCreationEvent event){
        event.put(AMEntities.ECLIPSE_FLICKER.get(),Bat.createAttributes().build());
    }
}
""",encoding="utf-8")
renderer.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.client;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.client.renderer.entity.BatRenderer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Temporary Bat geometry until original Flicker model is rebuilt. */
@Mod.EventBusSubscriber(modid="arsmagicalegacy",
    value=Dist.CLIENT,bus=Mod.EventBusSubscriber.Bus.MOD)
public final class EclipseFlickerRenderRegistration {
    private EclipseFlickerRenderRegistration(){}
    @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers event){
        // BatRenderer accepts Bat; Flicker is its subclass. The
        // explicit generic adapter avoids Java's invariant type mismatch.
        event.registerEntityRenderer(AMEntities.ECLIPSE_FLICKER.get(),
            ctx -> {
                @SuppressWarnings({"rawtypes","unchecked"})
                net.minecraft.client.renderer.entity.EntityRenderer<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseFlickerEntity> adapted =
                    (net.minecraft.client.renderer.entity.EntityRenderer)new BatRenderer(ctx);
                return adapted;
            });
    }
}
""",encoding="utf-8")
unique(init,
'    /**\n     * Empty method that is required for classloading',
"""    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseFlickerEntity>>
        ECLIPSE_FLICKER = ENTITY_TYPES.register("flicker",
        () -> EntityType.Builder.of(
            com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseFlickerEntity::new,
            MobCategory.AMBIENT).sized(0.45F,0.45F).clientTrackingRange(8).build("flicker"));

    /**
     * Empty method that is required for classloading""")
# Replace the existing placeholder lure (constructor only) with an actual
# server-side ticker. One captured jar consumes one genuine inventory item.
s=lure.read_text(encoding="utf-8")
if 'public final class FlickerLureBlockEntity extends BlockEntity {' not in s or 'public static void tick(' in s:
    raise RuntimeError("v1.14 expected original placeholder FlickerLureBlockEntity")
lure.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseFlickerEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.mana.EtheriumNetwork;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.items.IItemHandler;

/** Original Lure: redstone-powered random Flicker spawn (20 Etherium),
 * captures spawned Flickers once per 200 ticks into real empty nearby jars.
 * Source inventories are bounded and NEVER create phantom jar items.
 */
public final class FlickerLureBlockEntity extends BlockEntity {
    private static final Direction[] SIDES={
        Direction.NORTH,Direction.SOUTH,Direction.EAST,Direction.WEST};
    // Exact original 1.10.2 FlickerGenerationPool weights.
    private static final String[] TYPES={
        "air","arcane","earth","ender","fire",
        "ice","life","lightning","nature","water"};
    private static final int[] WEIGHTS={50,25,50,5,50,25,5,25,25,50};
    public FlickerLureBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.FLICKER_LURE.get(),pos,state);
    }
    public static String weightedAffinity(net.minecraft.util.RandomSource random){
        int ticket=random.nextInt(310);
        for(int i=0;i<TYPES.length;i++){
            ticket-=WEIGHTS[i];
            if(ticket<0)return TYPES[i];
        }
        return TYPES[TYPES.length-1];
    }
    public static void tick(Level world,BlockPos pos,FlickerLureBlockEntity lure){
        if(!(world instanceof ServerLevel level) || !level.hasChunkAt(pos))return;
        // Original capture interval 200 server ticks, independent of power.
        if(level.getGameTime()%200==0)captureNearby(level,pos);
        // Historical power + signal gate and 5% random roll per tick.
        if(!level.hasNeighborSignal(pos) || level.random.nextFloat()>=.05f)return;
        if(level.getEntitiesOfClass(EclipseFlickerEntity.class,
            new AABB(pos).inflate(10)).size()>=12)return;
        BlockPos spawnAt=pos.above();
        if(!level.hasChunkAt(spawnAt) || !level.getBlockState(spawnAt).isAir())return;
        EclipseFlickerEntity flicker=AMEntities.ECLIPSE_FLICKER.get().create(level);
        if(flicker==null)return;
        flicker.setFlickerAffinity(weightedAffinity(level.random));
        flicker.moveTo(pos.getX()+.5d,pos.getY()+1.5d,pos.getZ()+.5d,0,0);
        if(EtheriumNetwork.take(level,pos,20)!=20)return;
        level.addFreshEntity(flicker);
        lure.setChanged();
    }
    private static void captureNearby(ServerLevel level,BlockPos pos){
        var flickers=level.getEntitiesOfClass(EclipseFlickerEntity.class,
            new AABB(pos).inflate(5),f->f.isAlive());
        for(EclipseFlickerEntity flicker:flickers){
            if(captureOne(level,pos,flicker)){
                flicker.discard();
                break; // at most one genuine entity each capture cycle
            }
        }
    }
    private static boolean captureOne(ServerLevel level,BlockPos pos,
                                      EclipseFlickerEntity flicker){
        for(Direction direction:SIDES){
            BlockPos neighbor=pos.relative(direction);
            if(!level.hasChunkAt(neighbor))continue;
            BlockEntity block=level.getBlockEntity(neighbor);
            if(block==null)continue;
            IItemHandler inventory=block.getCapability(ForgeCapabilities.ITEM_HANDLER,
                direction.getOpposite()).orElse(null);
            if(inventory==null)continue;
            for(int slot=0;slot<Math.min(inventory.getSlots(),54);slot++){
                ItemStack sample=inventory.extractItem(slot,1,true);
                if(sample.isEmpty() || sample.getCount()!=1
                    || !EclipseFlickerJarItem.isJar(sample)
                    || EclipseFlickerJarItem.isFilled(sample))continue;
                ItemStack taken=inventory.extractItem(slot,1,false);
                if(taken.isEmpty())continue;
                if(taken.getCount()!=1 || !ItemStack.isSameItemSameTags(sample,taken)){
                    returnJar(inventory,slot,taken,level,pos);
                    continue;
                }
                ItemStack filled=taken.copy();
                if(!EclipseFlickerJarItem.fill(filled,flicker.getFlickerAffinity())){
                    returnJar(inventory,slot,taken,level,pos);
                    continue;
                }
                // Cannot discard the Flicker before the filled jar exists
                // either in an inventory or as a real world drop.
                returnJar(inventory,slot,filled,level,pos);
                return true;
            }
        }
        return false;
    }
    private static void returnJar(IItemHandler inventory,int slot,ItemStack jar,
                                  ServerLevel level,BlockPos pos){
        if(jar.isEmpty())return;
        ItemStack leftover=inventory.insertItem(slot,jar,false);
        for(int i=0;i<Math.min(inventory.getSlots(),54)&&!leftover.isEmpty();i++)
            leftover=inventory.insertItem(i,leftover,false);
        if(!leftover.isEmpty())Block.popResource(level,pos.above(),leftover);
    }
}
""",encoding="utf-8")
unique(block,
"        return lure || level.isClientSide ? null : (world,pos,st,be) -> {\n            if (be instanceof FlickerHabitatBlockEntity habitat) FlickerHabitatBlockEntity.tick(world,pos,habitat);",
"        return level.isClientSide ? null : (world,pos,st,be) -> {\n            if (be instanceof FlickerHabitatBlockEntity habitat) FlickerHabitatBlockEntity.tick(world,pos,habitat);\n            if (be instanceof FlickerLureBlockEntity lureTile) FlickerLureBlockEntity.tick(world,pos,lureTile);")

props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.113")!=1:
    raise RuntimeError("CP6 v1.14 must follow v1.13")
props.write_text(v.replace("mod_version=1.5.0-restored.113","mod_version=1.5.0-restored.114"),encoding="utf-8")
print("CP6 v1.14: registered real Flicker entity, original weighted affinities, powered/redstone Lure, inventory-safe automatic jar capture and manual catch; client model remains temporary")
