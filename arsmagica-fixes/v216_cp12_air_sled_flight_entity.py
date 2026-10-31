#!/usr/bin/env python3
"""CP12 v2.16 – historical rideable Air Sled as real server-authoritative mob.

Source reference: Mithion/ArsMagica2 EntityAirSled, ItemAirSled,
ModelAirGuardianHoverball and RenderAirSled. Original controls: steer
from rider yaw, strafe and forward, climb/dive by looking, falling when
unridden, crouch+use converts back into Soulbound item. The Air Guardian
has an original 30% player-kill Air Sled drop, missing since CP9.
One actual EntityType/Item, no dummy fake class or second flight system.
Client uses two matching 6x6 cubes and upstream Air Guardian PNG, but
original rotating cube UV/lighting must still be checked in CP14.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v216_cp12_air_sled_flight_entity.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def new(relative,code):
 p=src/relative;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP12 v2.16 already exists: "+relative)
 p.write_text(code,encoding="utf-8")
def swap(relative,old,replacement):
 p=src/relative;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP12 v2.16 changed source anchor "+relative+": "+repr(old[:120]))
 p.write_text(s.replace(old,replacement,1),encoding="utf-8")

new("common/entity/EclipseAirSled.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Original EntityAirSled: the Air Guardian's stand-on hoverball.
 * The rider's vanilla vehicle-input packet supplies xxa/zza/yaw/pitch;
 * only a living controlling player steers, no permission bypass via
 * invented client-to-server packets. No block placement or griefing.
 */
public final class EclipseAirSled extends PathfinderMob {
    public static final double MAX_HORIZONTAL=0.75d;
    public static final double MAX_VERTICAL=0.38d;
    private boolean isOriginalSoulbound=true;
    public EclipseAirSled(EntityType<? extends EclipseAirSled> type,Level level){
        super(type,level);
        setPersistenceRequired();
    }
    public static AttributeSupplier.Builder createAttributes(){
        return Mob.createMobAttributes()
            .add(Attributes.MAX_HEALTH,10d)
            .add(Attributes.MOVEMENT_SPEED,.3d)
            .add(Attributes.FOLLOW_RANGE,8d);
    }
    @Override protected void registerGoals(){} // vehicle, not a monster AI
    @Override public boolean removeWhenFarAway(double distance){return false;}
    @Override public boolean isPushable(){return false;}
    @Override protected boolean canAddPassenger(Entity passenger){
        return !isVehicle() && passenger instanceof Player;
    }
    @Override public LivingEntity getControllingPassenger(){
        return getFirstPassenger() instanceof LivingEntity living?living:null;
    }
    @Override public double getPassengersRidingOffset(){return 1.45d;}
    @Override protected void positionRider(Entity passenger,MoveFunction callback){
        if(hasPassenger(passenger))
            callback.accept(passenger,getX(),getY()+1.45d,getZ());
    }
    @Override public InteractionResult mobInteract(Player player,InteractionHand hand){
        if(level().isClientSide())return InteractionResult.SUCCESS;
        if(player.isShiftKeyDown()){
            if(isVehicle())return InteractionResult.CONSUME;
            ItemStack returning=new ItemStack(AMItems.AIR_SLED.get());
            if(isOriginalSoulbound)
                returning.getOrCreateTag().putBoolean("cp11Soulbound",true);
            if(!player.getInventory().add(returning))
                player.drop(returning,false);
            discard();
            return InteractionResult.CONSUME;
        }
        if(isVehicle() && !hasPassenger(player))return InteractionResult.CONSUME;
        player.startRiding(this);
        return InteractionResult.CONSUME;
    }
    public void fromItemStack(ItemStack stack){
        isOriginalSoulbound=stack.hasTag()
            &&stack.getTag().getBoolean("cp11Soulbound");
    }
    @Override public void travel(Vec3 input){
        LivingEntity rider=getControllingPassenger();
        if(rider instanceof Player player && isVehicle()){
            setNoGravity(true);
            setYRot(player.getYRot());
            yRotO=getYRot();
            setXRot(player.getXRot()*.5f);
            setYHeadRot(getYRot());
            setYBodyRot(getYRot());
            float forward=player.zza;
            if(forward<0f)forward*=.25f; // original backward quarter speed
            float strafe=player.xxa*.5f;
            Vec3 facing=Vec3.directionFromRotation(player.getXRot(),player.getYRot());
            Vec3 lateral=new Vec3(facing.z,0d,-facing.x);
            Vec3 steering=facing.scale(forward*.065d)
                .add(lateral.scale(strafe*.035d));
            Vec3 velocity=getDeltaMovement().scale(.91d).add(steering);
            double horizontal=Math.hypot(velocity.x,velocity.z);
            if(horizontal>MAX_HORIZONTAL)velocity=new Vec3(
                velocity.x*MAX_HORIZONTAL/horizontal,velocity.y,
                velocity.z*MAX_HORIZONTAL/horizontal);
            velocity=new Vec3(velocity.x,
                Math.max(-MAX_VERTICAL,Math.min(MAX_VERTICAL,velocity.y)),
                velocity.z);
            setDeltaMovement(velocity);
            move(MoverType.SELF,velocity);
            fallDistance=0;
            hasImpulse=true;
            return;
        }
        setNoGravity(false);
        if(!onGround()&&!isInWater())
            setDeltaMovement(getDeltaMovement().multiply(.7d,1d,.7d)
                .add(0d,-.07d,0d));
        else setDeltaMovement(getDeltaMovement().scale(.7d));
        move(MoverType.SELF,getDeltaMovement());
        fallDistance=0;
    }
    @Override protected void checkFallDamage(double y,boolean onGround,
                                               net.minecraft.world.level.block.state.BlockState state,
                                               net.minecraft.core.BlockPos pos){
        fallDistance=0;
    }
    @Override protected void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        tag.putBoolean("cp12Soulbound",isOriginalSoulbound);
    }
    @Override protected void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        isOriginalSoulbound=tag.getBoolean("cp12Soulbound");
    }
}
""")

new("common/item/EclipseAirSledItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseAirSled;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.phys.Vec3;

/** Real original Air Guardian sled item. Only consume after confirmed
 * successful server spawn, with loaded chunk/collision/worldborder checks.
 */
public final class EclipseAirSledItem extends Item {
    public EclipseAirSledItem(){super(new Properties().stacksTo(1));}
    @Override public InteractionResult useOn(UseOnContext context){
        if(!(context.getLevel() instanceof ServerLevel level))
            return InteractionResult.SUCCESS;
        BlockPos pos=context.getClickedPos().relative(context.getClickedFace());
        if(!level.hasChunkAt(pos)||!level.getWorldBorder().isWithinBounds(pos))
            return InteractionResult.FAIL;
        EclipseAirSled sled=AMEntities.AIR_SLED.get().create(level);
        if(sled==null)return InteractionResult.FAIL;
        Vec3 spawn=Vec3.atBottomCenterOf(pos).add(0d,.1d,0d);
        sled.moveTo(spawn.x,spawn.y,spawn.z,
            context.getPlayer()!=null?context.getPlayer().getYRot():0f,0f);
        sled.fromItemStack(context.getItemInHand());
        if(!level.noCollision(sled,sled.getBoundingBox())
           ||!level.addFreshEntity(sled))return InteractionResult.FAIL;
        if(context.getPlayer()==null||!context.getPlayer().getAbilities().instabuild)
            context.getItemInHand().shrink(1);
        return InteractionResult.CONSUME;
    }
}
""")

new("client/model/EclipseAirSledModel.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.model;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseAirSled;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.resources.ResourceLocation;

/** Two 6x6x6 crossing cubes at the original Air Sled pivot, animated
 * like Mithion's public ModelAirGuardianHoverball. */
public final class EclipseAirSledModel extends EntityModel<EclipseAirSled> {
    public static final ModelLayerLocation LAYER_LOCATION=new ModelLayerLocation(
        new ResourceLocation("arsmagicalegacy","cp12_air_sled"),"main");
    private final ModelPart first;
    private final ModelPart second;
    public EclipseAirSledModel(ModelPart root){
        first=root.getChild("first");
        second=root.getChild("second");
    }
    public static LayerDefinition createBodyLayer(){
        MeshDefinition mesh=new MeshDefinition();
        PartDefinition root=mesh.getRoot();
        root.addOrReplaceChild("first",
            CubeListBuilder.create().texOffs(21,0)
                .addBox(-3f,-3f,-3f,6f,6f,6f),
            PartPose.offset(0f,10f,0f));
        root.addOrReplaceChild("second",
            CubeListBuilder.create().texOffs(21,0)
                .addBox(-3f,-3f,-3f,6f,6f,6f),
            PartPose.offset(0f,10f,0f));
        return LayerDefinition.create(mesh,64,64);
    }
    @Override public void setupAnim(EclipseAirSled entity,float limbSwing,
            float limbSwingAmount,float ageInTicks,float yaw,float pitch){
        float angle=ageInTicks*.050f;
        first.xRot=angle+.7853982f;
        first.yRot=angle;
        first.zRot=angle+.7853982f;
        second.xRot=-angle;
        second.yRot=-angle;
        second.zRot=angle-.7853982f;
    }
    @Override public void renderToBuffer(PoseStack pose,VertexConsumer buffer,
            int light,int overlay,float r,float g,float b,float alpha){
        first.render(pose,buffer,light,overlay,r,g,b,alpha);
        second.render(pose,buffer,light,overlay,r,g,b,alpha);
    }
}
""")
new("client/renderer/entity/EclipseAirSledRenderer.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseAirSledModel;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseAirSled;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

/** Public AM2 ModelAirGuardianHoverball texture, NOT an empty renderer. */
public final class EclipseAirSledRenderer
   extends MobRenderer<EclipseAirSled,EclipseAirSledModel>{
    private static final ResourceLocation TEXTURE=new ResourceLocation(
        "arsmagicalegacy","textures/entity/air_guardian.png");
    public EclipseAirSledRenderer(EntityRendererProvider.Context ctx){
        super(ctx,new EclipseAirSledModel(
            ctx.bakeLayer(EclipseAirSledModel.LAYER_LOCATION)),.45f);
    }
    @Override public ResourceLocation getTextureLocation(EclipseAirSled sled){
        return TEXTURE;
    }
}
""")

swap("common/init/AMEntities.java",
'    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX',
'''    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseAirSled>> AIR_SLED =
        ENTITY_TYPES.register("air_sled", () -> EntityType.Builder.of(
            com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseAirSled::new,
            MobCategory.MISC).clientTrackingRange(10).updateInterval(1).sized(.65f,1.0f).build("air_sled"));
    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX''')
swap("common/init/AMItems.java",
'    RegistryObject<InfinityOrbItem>              INFINITY_ORB',
'''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAirSledItem>
        AIR_SLED = ITEMS.register("air_sled", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAirSledItem::new);
    RegistryObject<InfinityOrbItem>              INFINITY_ORB''')
swap("common/handler/EventHandler.java",
'        event.put(AMEntities.MAGE_VILLAGER.get(), net.minecraft.world.entity.npc.Villager.createAttributes().build());',
'''        event.put(AMEntities.MAGE_VILLAGER.get(), net.minecraft.world.entity.npc.Villager.createAttributes().build());
        event.put(AMEntities.AIR_SLED.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseAirSled.createAttributes().build());''')
swap("client/ClientInit.java",
'        event.registerLayerDefinition(DryadModel.LAYER_LOCATION, DryadModel::createBodyLayer);',
'''        event.registerLayerDefinition(DryadModel.LAYER_LOCATION, DryadModel::createBodyLayer);
        event.registerLayerDefinition(com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseAirSledModel.LAYER_LOCATION,
            com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseAirSledModel::createBodyLayer);''')
swap("client/ClientInit.java",
'        event.registerEntityRenderer(AMEntities.AIR_GUARDIAN.get(), context -> new AMGeckolibRenderer<>(context, new AMGeckolibHeadModel<>("air_guardian")));',
'''        event.registerEntityRenderer(AMEntities.AIR_GUARDIAN.get(), context -> new AMGeckolibRenderer<>(context, new AMGeckolibHeadModel<>("air_guardian")));
        event.registerEntityRenderer(AMEntities.AIR_SLED.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseAirSledRenderer::new);''')

# Historical Air Guardian 30%-on-player-kill Sled. Source CP9 v1.78
# restored nine other rare drop pools, but Air Sled was intentionally deferred.
p=root/"src/main/generated/data/arsmagicalegacy/loot_tables/entities/air_guardian.json"
d=json.loads(p.read_text(encoding="utf-8"))
if len(d.get("pools",[]))!=2:raise RuntimeError("CP12 Air Guardian loot mismatch after CP9")
d["pools"].append({"rolls":1,"bonus_rolls":0,"conditions":[
   {"condition":"minecraft:killed_by_player"},
   {"condition":"minecraft:random_chance","chance":0.30}],
   "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:air_sled",
               "functions":[{"function":"minecraft:set_nbt",
                             "tag":"{cp11Soulbound:1b}"}]}]})
p.write_text(json.dumps(d,indent=2)+"\n",encoding="utf-8")
swap("common/item/EclipseGuardianSoulboundEvents.java",
'        return i==AMItems.ARCANE_GUARDIAN_SPELLBOOK.get()',
'''        return i==AMItems.AIR_SLED.get()
            ||i==AMItems.ARCANE_GUARDIAN_SPELLBOOK.get()''')

assets=root/"src/main/resources/assets/arsmagicalegacy"
model=assets/"models/item/air_sled.json"
model.parent.mkdir(parents=True,exist_ok=True)
desired_model={"parent":"minecraft:item/generated",
               "textures":{"layer0":"arsmagicalegacy:item/air_sled"}}
if model.exists():
    prior=json.loads(model.read_text(encoding="utf-8"))
    if not isinstance(prior,dict) or not isinstance(prior.get("parent"),str):
        raise RuntimeError("CP12 invalid existing Air Sled item model")
    print("CP12 preserving existing Air Sled item model")
else:
    model.write_text(json.dumps(desired_model,indent=2)+"\n",encoding="utf-8")
# The original ItemAirSled did not supply an icon (entity-only
# custom renderer). Generate a modest fallback from PNG's raw RGBA:
# teal/gold 16x16 symbol until original item renderer is restored CP14.
import zlib,struct
w=h=16
pixels=[]
for y in range(h):
 row=bytearray([0])
 for x in range(w):
    dx=x-7.5;dy=y-7.5;dist=(dx*dx+dy*dy)**.5
    if dist>7.1:color=(0,0,0,0)
    elif 3.7<dist<5.1:color=(220,208,111,255)
    elif 2.4<dist<3.5:color=(70,188,216,255)
    elif dist<=2.4:color=(239,234,179,255)
    else:color=(45,76,91,255)
    row+=bytes(color)
 pixels.append(bytes(row))
def chunk(t,data):return struct.pack(">I",len(data))+t+data+struct.pack(">I",zlib.crc32(t+data)&0xffffffff)
png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">2I5B",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(pixels)))+chunk(b"IEND",b"")
texture=assets/"textures/item/air_sled.png"
texture.parent.mkdir(parents=True,exist_ok=True)
if texture.exists():
    prior=texture.read_bytes()
    if not prior.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError("CP12 existing Air Sled icon is not a PNG")
    print("CP12 preserving existing Air Sled PNG")
else:
    texture.write_bytes(png)
for lang,name in (("en_us","Air Sled"),("de_de","Luftschlitten")):
 p=assets/"lang"/(lang+".json")
 d=json.loads(p.read_text(encoding="utf-8"))
 d["item.arsmagicalegacy.air_sled"]=name
 d["entity.arsmagicalegacy.air_sled"]=name
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
p=root/"gradle.properties"
s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.215")!=1:raise RuntimeError("CP12 v2.16 requires v2.15")
p.write_text(s.replace("mod_version=1.5.0-restored.215","mod_version=1.5.0-restored.216"),encoding="utf-8")
print("CP12 v2.16 real flying Air Sled Entity+item+rotating model, 30% original Air Guardian drop, Soulbound transfer; no Forge build")
