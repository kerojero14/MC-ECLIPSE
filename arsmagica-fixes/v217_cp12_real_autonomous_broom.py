#!/usr/bin/env python3
"""CP12 v2.17 – historical non-rideable Magic Broom item collector.

Original EntityBroom, ItemMagicBroom, EntityBroomInventory and pickup/
chest-deposit AI: ten slots, bind to an inventory block, find dropped
items within 8 blocks, path to them, save held loot, return/deposit to
bound chest, retrieve broom with Magitech Staff. The modern branch has
no registered Magitech Staff, so its EXISTING Crystal Wrench is an
explicit tool substitute. Unlike a claimed flying broom, this is
an autonomous magical porter, faithful to the historical function.
No duplicate pickup or loss on partial transfers, modded IItemHandlers
supported, paths/chunks bounded; no arbitrary chunk loading.
"""
from pathlib import Path
import json,sys,base64,struct,zlib,re
if len(sys.argv)!=2:raise SystemExit("Usage: v217_cp12_real_autonomous_broom.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def new(rel,data):
 p=src/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  # The previous restoration already has a Magic Broom implementation.
  # Replace only an unambiguous same-package, same-name Java source;
  # preserve all other files and reject unrelated collisions.
  existing=p.read_text(encoding="utf-8")
  klass=p.stem
  package="package com.github.minecraftschurlimods.arsmagicalegacy."+(
   "common.item" if rel.startswith("common/item/")
   else "common.entity" if rel.startswith("common/entity/")
   else "client.model" if rel.startswith("client/model/")
   else "client.renderer.entity" if rel.startswith("client/renderer/entity/")
   else "INVALID")+";"
  if package not in existing or len(re.findall(
       r"\bclass\s+"+re.escape(klass)+r"\b",existing))!=1:
   raise RuntimeError("CP12 incompatible existing broom source "+rel)
  print("CP12 updating existing same-name Magic Broom source:",rel)
 p.write_text(data,encoding="utf-8")
def swap(rel,old,replacement):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP12 v2.17 source drift "+rel+" "+repr(old[:110]))
 p.write_text(s.replace(old,replacement,1),encoding="utf-8")
new("common/entity/EclipseMagicBroom.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.items.IItemHandler;
import net.minecraftforge.items.ItemHandlerHelper;
import java.util.List;
import java.util.UUID;

/** Real historical EntityBroom – autonomous chest-bound item porter.
 * NOT a flying/rideable broom; historic EntityBroom had 10-slot
 * EntityBroomInventory, item pickup and chest deposit tasks.
 *
 * Strictly server-side inventory mutation and near-chest navigation
 * avoid spawn-item duplicates, pulling from unloaded chunks and arbitrary
 * long-distance deposits; all stored items persist on Save/Load.
 */
public final class EclipseMagicBroom extends PathfinderMob {
    public static final int SLOT_COUNT=10;
    public static final double PICKUP_RANGE=8d;
    public static final double MAX_CHEST_RANGE=16d;
    private final SimpleContainer items=new SimpleContainer(SLOT_COUNT);
    private BlockPos chestPos;
    private UUID owner;
    private ItemEntity targetItem;
    private int depositDelay=0;
    private int stuckTicks=0;
    private net.minecraft.world.phys.Vec3 lastPosition;
    public EclipseMagicBroom(EntityType<? extends EclipseMagicBroom> type,Level level){
        super(type,level);setPersistenceRequired();xpReward=0;
    }
    public static AttributeSupplier.Builder createAttributes(){
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH,12d)
            .add(Attributes.MOVEMENT_SPEED,.48d).add(Attributes.FOLLOW_RANGE,16d);
    }
    @Override protected void registerGoals(){
        goalSelector.addGoal(0,new FloatGoal(this));
    }
    @Override public boolean removeWhenFarAway(double distance){return false;}
    @Override public boolean isPushable(){return false;}
    public SimpleContainer broomInventory(){return items;}
    public BlockPos chestLocation(){return chestPos;}
    public UUID owner(){return owner;}
    public void configureChest(BlockPos position,UUID ownerId){
        chestPos=position.immutable();owner=ownerId;
    }
    public boolean hasItems(){
        for(int i=0;i<SLOT_COUNT;i++)if(!items.getItem(i).isEmpty())return true;
        return false;
    }
    public boolean hasRoom(ItemStack probe){
        if(probe.isEmpty())return false;
        for(int i=0;i<SLOT_COUNT;i++){
            ItemStack in=items.getItem(i);
            if(in.isEmpty())return true;
            if(ItemStack.isSameItemSameTags(probe,in)
               &&in.getCount()<Math.min(in.getMaxStackSize(),items.getMaxStackSize()))
                return true;
        }
        return false;
    }
    private boolean chestLoaded(ServerLevel server){
        return chestPos!=null &&server.hasChunkAt(chestPos)
            &&server.getWorldBorder().isWithinBounds(chestPos);
    }
    /** Returns false for non-inventory or unloaded chest. */
    public static boolean isValidChest(ServerLevel server,BlockPos pos){
        if(!server.hasChunkAt(pos))return false;
        BlockEntity block=server.getBlockEntity(pos);
        if(block==null)return false;
        if(block instanceof Container)return true;
        return block.getCapability(ForgeCapabilities.ITEM_HANDLER,Direction.UP)
             .isPresent();
    }
    private ItemStack insertChest(ServerLevel server,ItemStack stack){
        if(!chestLoaded(server)||stack.isEmpty())return stack;
        BlockEntity chest=server.getBlockEntity(chestPos);
        if(chest==null)return stack;
        var handler=chest.getCapability(ForgeCapabilities.ITEM_HANDLER,Direction.UP);
        if(handler.isPresent()){
            IItemHandler inventory=handler.orElseThrow(
                ()->new IllegalStateException("Chest handler disappeared"));
            return ItemHandlerHelper.insertItem(inventory,stack.copy(),false);
        }
        if(!(chest instanceof Container container))return stack;
        // Actual vanilla chest fallback, preserving every remainder.
        ItemStack remainder=stack.copy();
        for(int i=0;i<container.getContainerSize()&&!remainder.isEmpty();i++){
            ItemStack current=container.getItem(i);
            if(!current.isEmpty()&&ItemStack.isSameItemSameTags(current,remainder)
              &&container.canPlaceItem(i,remainder)){
                int space=Math.min(current.getMaxStackSize(),container.getMaxStackSize())
                          -current.getCount();
                if(space>0){
                    int transfer=Math.min(space,remainder.getCount());
                    current.grow(transfer);remainder.shrink(transfer);
                    container.setChanged();
                }
            }
        }
        for(int i=0;i<container.getContainerSize()&&!remainder.isEmpty();i++){
            if(!container.getItem(i).isEmpty()
               ||!container.canPlaceItem(i,remainder))continue;
            int amount=Math.min(remainder.getCount(),container.getMaxStackSize());
            ItemStack moved=remainder.copy();
            moved.setCount(amount);
            container.setItem(i,moved);
            remainder.shrink(amount);
            container.setChanged();
        }
        return remainder;
    }
    /** Exactly one local player/other-mod source stack is mutated:
     * the ItemEntity count. Never discard a partial remainder.
     */
    public boolean collect(ItemEntity drop){
        if(!(level() instanceof ServerLevel)||!drop.isAlive()
           ||distanceToSqr(drop)>5d)return false;
        ItemStack found=drop.getItem();
        if(!hasRoom(found))return false;
        if(drop.getOwner()!=null && !drop.getOwner().equals(owner))return false;
        ItemStack leftover=items.addItem(found.copy());
        if(leftover.getCount()==found.getCount())return false;
        if(leftover.isEmpty())drop.discard();
        else drop.setItem(leftover);
        targetItem=null;
        return true;
    }
    /** Server and GameTests invoke this directly to verify partial
     * transfers, even when the target has only one free item slot.
     */
    public int depositOnce(){
        if(!(level() instanceof ServerLevel server)||!chestLoaded(server))
            return 0;
        int moved=0;
        for(int i=0;i<SLOT_COUNT;i++){
            ItemStack stack=items.getItem(i);
            if(stack.isEmpty())continue;
            ItemStack leftover=insertChest(server,stack);
            int delta=stack.getCount()-leftover.getCount();
            if(delta<0)throw new IllegalStateException("Broom chest duplicated stack");
            if(delta>0){
                items.setItem(i,leftover);
                moved+=delta;
            }
        }
        return moved;
    }
    private ItemEntity closestItem(ServerLevel server){
        AABB area=getBoundingBox().inflate(PICKUP_RANGE,2d,PICKUP_RANGE);
        List<ItemEntity> list=server.getEntitiesOfClass(ItemEntity.class,area,
          drop->drop.isAlive()&&!drop.getItem().isEmpty()
           &&hasRoom(drop.getItem())
           &&(drop.getOwner()==null||drop.getOwner().equals(owner))
           &&chestPos!=null&&drop.blockPosition().distSqr(chestPos)<=256d);
        ItemEntity best=null;double nearest=Double.MAX_VALUE;
        for(ItemEntity drop:list){
            double distance=distanceToSqr(drop);
            if(distance<nearest){nearest=distance;best=drop;}
        }
        return best;
    }
    @Override public void aiStep(){
        super.aiStep();
        if(!(level() instanceof ServerLevel server)||chestPos==null
            ||!isAlive()||tickCount%5!=0)return;
        if(!chestLoaded(server)){
            getNavigation().stop();targetItem=null;return;
        }
        if(lastPosition!=null&&position().distanceToSqr(lastPosition)<.04d)
            stuckTicks+=5;
        else stuckTicks=0;
        lastPosition=position();
        if(stuckTicks>40){
            targetItem=null;getNavigation().stop();
            stuckTicks=0; // retry path after 40 idle ticks
        }
        if(distanceToSqr(chestPos.getX()+.5,chestPos.getY()+.5,
                          chestPos.getZ()+.5)>MAX_CHEST_RANGE*MAX_CHEST_RANGE){
            targetItem=null;
            getNavigation().moveTo(chestPos.getX()+.5,
                chestPos.getY(),chestPos.getZ()+.5,.60d);
            return;
        }
        if(hasItems() && (targetItem==null || !targetItem.isAlive()
           ||!hasRoom(targetItem.getItem()))){
            double distance=distanceToSqr(chestPos.getX()+.5,
                                        chestPos.getY()+.5,chestPos.getZ()+.5);
            if(distance>9d){
                getNavigation().moveTo(chestPos.getX()+.5,
                     chestPos.getY(),chestPos.getZ()+.5,.55d);
                return;
            }
            if(++depositDelay>=2){depositOnce();depositDelay=0;}
            if(hasItems())return; // chest is full – keep stack in broom
        }
        if(targetItem==null||!targetItem.isAlive()
           ||!hasRoom(targetItem.getItem())
           ||distanceToSqr(targetItem)>PICKUP_RANGE*PICKUP_RANGE)
            targetItem=closestItem(server);
        if(targetItem==null){
            if(hasItems())getNavigation().moveTo(
                chestPos.getX()+.5,chestPos.getY(),chestPos.getZ()+.5,.55d);
            return;
        }
        if(distanceToSqr(targetItem)<=5d)collect(targetItem);
        else getNavigation().moveTo(targetItem,.55d);
    }
    private void dropStoredItems(){
        if(level().isClientSide())return;
        for(int i=0;i<SLOT_COUNT;i++){
            ItemStack stack=items.removeItemNoUpdate(i);
            if(!stack.isEmpty())spawnAtLocation(stack);
        }
    }
    @Override public InteractionResult mobInteract(Player player,InteractionHand hand){
        // Original retrieval required Magitech Staff (not currently
        // registered in 1.20.1). Existing Crystal Wrench is substitute.
        if(!player.isShiftKeyDown()
           ||!player.getItemInHand(hand).is(AMItems.CRYSTAL_WRENCH.get()))
            return InteractionResult.PASS;
        if(owner!=null&&!owner.equals(player.getUUID()))
            return InteractionResult.FAIL;
        if(level().isClientSide())return InteractionResult.SUCCESS;
        dropStoredItems();
        spawnAtLocation(new ItemStack(AMItems.MAGIC_BROOM.get()));
        discard();
        return InteractionResult.CONSUME;
    }
    @Override public void die(DamageSource source){
        dropStoredItems();
        super.die(source);
    }
    @Override public boolean causeFallDamage(float fallDistance,float mult,
                                              DamageSource damage){return false;}
    @Override public void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        if(chestPos!=null)tag.putLong("cp12ChestPos",chestPos.asLong());
        if(owner!=null)tag.putUUID("cp12Owner",owner);
        ListTag stacks=new ListTag();
        for(int i=0;i<SLOT_COUNT;i++){
            ItemStack stack=items.getItem(i);
            if(stack.isEmpty())continue;
            CompoundTag item=stack.save(new CompoundTag());
            item.putByte("Slot",(byte)i);
            stacks.add(item);
        }
        tag.put("cp12BroomInventory",stacks);
    }
    @Override public void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        chestPos=tag.contains("cp12ChestPos",Tag.TAG_LONG)
           ?BlockPos.of(tag.getLong("cp12ChestPos")):null;
        owner=tag.hasUUID("cp12Owner")?tag.getUUID("cp12Owner"):null;
        items.clearContent();
        ListTag stored=tag.getList("cp12BroomInventory",Tag.TAG_COMPOUND);
        for(int i=0;i<stored.size();i++){
            CompoundTag item=stored.getCompound(i);
            int slot=item.getByte("Slot")&255;
            if(slot>=0&&slot<SLOT_COUNT)
                items.setItem(slot,ItemStack.of(item));
        }
    }
}
""")
new("common/item/EclipseMagicBroomItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseMagicBroom;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.phys.Vec3;

/** Original ItemMagicBroom: use ON a chest/inventory to bind, not ride.
 * Spawn the real ten-slot porter and consume exactly ONE item only
 * after successful server-side validation/Entity creation.
 */
public final class EclipseMagicBroomItem extends Item {
    public EclipseMagicBroomItem(){super(new Properties().stacksTo(1));}
    @Override public InteractionResult useOn(UseOnContext ctx){
        if(!(ctx.getLevel() instanceof ServerLevel server))
            return InteractionResult.SUCCESS;
        BlockPos chest=ctx.getClickedPos();
        if(ctx.getPlayer()==null||!EclipseMagicBroom.isValidChest(server,chest))
            return InteractionResult.FAIL;
        BlockPos near=chest.relative(ctx.getClickedFace());
        if(!server.hasChunkAt(near)
           ||!server.getWorldBorder().isWithinBounds(near))return InteractionResult.FAIL;
        EclipseMagicBroom broom=AMEntities.MAGIC_BROOM.get().create(server);
        if(broom==null)return InteractionResult.FAIL;
        Vec3 pos=Vec3.atBottomCenterOf(near);
        broom.moveTo(pos.x,pos.y,pos.z,ctx.getPlayer().getYRot(),0f);
        broom.configureChest(chest,ctx.getPlayer().getUUID());
        if(!server.noCollision(broom,broom.getBoundingBox())
            ||!server.addFreshEntity(broom))return InteractionResult.FAIL;
        if(!ctx.getPlayer().getAbilities().instabuild)
            ctx.getItemInHand().shrink(1);
        return InteractionResult.CONSUME;
    }
}
""")
new("client/model/EclipseMagicBroomModel.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.model;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseMagicBroom;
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

/** Original ModelBroom: one 1x21x1 handle and one 9x7x1 brush,
 * swung around the same pivot while travelling to a dropped item.
 */
public final class EclipseMagicBroomModel extends EntityModel<EclipseMagicBroom> {
    public static final ModelLayerLocation LAYER_LOCATION=new ModelLayerLocation(
        new ResourceLocation("arsmagicalegacy","cp12_magic_broom"),"main");
    private final ModelPart handle,brush;
    public EclipseMagicBroomModel(ModelPart root){
        handle=root.getChild("handle");brush=root.getChild("brush");
    }
    public static LayerDefinition createBodyLayer(){
        MeshDefinition mesh=new MeshDefinition();
        PartDefinition root=mesh.getRoot();
        root.addOrReplaceChild("handle",
            CubeListBuilder.create().texOffs(0,9)
                .addBox(0f,0f,0f,1f,21f,1f),
            PartPose.offset(0f,-4f,0f));
        root.addOrReplaceChild("brush",
            CubeListBuilder.create().texOffs(0,0)
                .addBox(-4f,21f,0f,9f,7f,1f),
            PartPose.offset(0f,-4f,0f));
        return LayerDefinition.create(mesh,32,32);
    }
    @Override public void setupAnim(EclipseMagicBroom broom,float limb,
            float amount,float age,float yaw,float pitch){
        float swing=Math.max(-.55f,Math.min(.55f,
            (float)Math.sin(age*.3f)*amount*.55f));
        handle.xRot=swing;brush.xRot=swing;
    }
    @Override public void renderToBuffer(PoseStack pose,VertexConsumer buffer,
            int light,int overlay,float r,float g,float b,float alpha){
        handle.render(pose,buffer,light,overlay,r,g,b,alpha);
        brush.render(pose,buffer,light,overlay,r,g,b,alpha);
    }
}
""")
new("client/renderer/entity/EclipseMagicBroomRenderer.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseMagicBroomModel;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseMagicBroom;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

public final class EclipseMagicBroomRenderer
    extends MobRenderer<EclipseMagicBroom,EclipseMagicBroomModel>{
    private static final ResourceLocation TEXTURE=new ResourceLocation(
        "arsmagicalegacy","textures/entity/magic_broom.png");
    public EclipseMagicBroomRenderer(EntityRendererProvider.Context ctx){
        super(ctx,new EclipseMagicBroomModel(
            ctx.bakeLayer(EclipseMagicBroomModel.LAYER_LOCATION)),.4f);
    }
    @Override public ResourceLocation getTextureLocation(EclipseMagicBroom broom){
        return TEXTURE;
    }
}
""")
swap("common/init/AMEntities.java",
'    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX',
'''    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseMagicBroom>> MAGIC_BROOM =
        ENTITY_TYPES.register("magic_broom", () -> EntityType.Builder.of(
            com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseMagicBroom::new,
            MobCategory.MISC).clientTrackingRange(8).updateInterval(3).sized(.55f,.75f).build("magic_broom"));
    RegistryObject<EntityType<ManaVortex>>        MANA_VORTEX''')
swap("common/init/AMItems.java",
'    RegistryObject<InfinityOrbItem>              INFINITY_ORB',
'''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseMagicBroomItem>
        MAGIC_BROOM = ITEMS.register("magic_broom", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseMagicBroomItem::new);
    RegistryObject<InfinityOrbItem>              INFINITY_ORB''')
swap("common/handler/EventHandler.java",
'''        event.put(AMEntities.AIR_SLED.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseAirSled.createAttributes().build());''',
'''        event.put(AMEntities.AIR_SLED.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseAirSled.createAttributes().build());
        event.put(AMEntities.MAGIC_BROOM.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseMagicBroom.createAttributes().build());''')
swap("client/ClientInit.java",
'''        event.registerLayerDefinition(com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseAirSledModel.LAYER_LOCATION,
            com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseAirSledModel::createBodyLayer);''',
'''        event.registerLayerDefinition(com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseAirSledModel.LAYER_LOCATION,
            com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseAirSledModel::createBodyLayer);
        event.registerLayerDefinition(com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseMagicBroomModel.LAYER_LOCATION,
            com.github.minecraftschurlimods.arsmagicalegacy.client.model.EclipseMagicBroomModel::createBodyLayer);''')
swap("client/ClientInit.java",
'''        event.registerEntityRenderer(AMEntities.AIR_SLED.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseAirSledRenderer::new);''',
'''        event.registerEntityRenderer(AMEntities.AIR_SLED.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseAirSledRenderer::new);
        event.registerEntityRenderer(AMEntities.MAGIC_BROOM.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseMagicBroomRenderer::new);''')
# Earlier restoration layers may already register the same two items.
# Preserve the CP12 item class and ensure a single registry field per ID.
registry=src/"common/init/AMItems.java"
lines=registry.read_text(encoding="utf-8").splitlines(keepends=True)
for item_id,symbol in (("air_sled","AIR_SLED"),("magic_broom","MAGIC_BROOM")):
 matches=[i for i,line in enumerate(lines)
          if 'ITEMS.register("'+item_id+'"' in line
          and not line.lstrip().startswith("//")]
 if not matches:
  raise RuntimeError("CP12 missing item registration "+item_id)
 if len(matches)>1:
  for i in matches:
   if not re.search(r"\b"+symbol+r"\s*=\s*ITEMS\.register",lines[i]):
    raise RuntimeError("CP12 conflicting item registry symbol "+item_id+
                       " "+repr(lines[i][:160]))
  expected_type=("EclipseAirSledItem" if item_id=="air_sled"
                 else "EclipseMagicBroomItem")
  typed=[i for i in matches if expected_type in
         (lines[i-1]+lines[i] if i>0 else lines[i])]
  if not typed:
   raise RuntimeError("CP12 missing functional typed item registration "+item_id)
  # Multiple restoration layers can register the SAME functional class.
  # Keep the latest declaration; discard earlier duplicate fields.
  keep=typed[-1]
  for i in reversed([i for i in matches if i!=keep]):
   # Remove the declaration and its preceding type-only line if needed.
   if i>0 and lines[i-1].lstrip().startswith("RegistryObject<") and (
       "=" not in lines[i-1] and ";" not in lines[i-1]):
    del lines[i-1:i+1]
   else:
    del lines[i]
  print("CP12 deduplicated existing item registration:",item_id,
        "kept functional",expected_type,"removed",len(matches)-1)
registry.write_text("".join(lines),encoding="utf-8")
# Public original broom texture (32x32).
asset=root/"src/main/resources/assets/arsmagicalegacy"
texture=asset/"textures/entity/magic_broom.png"
texture.parent.mkdir(parents=True,exist_ok=True)
if texture.exists():
 existing_png=texture.read_bytes()
 if not existing_png.startswith(b"\x89PNG\r\n\x1a\n"):
  raise RuntimeError("CP12 invalid existing broom entity PNG")
 print("CP12 preserving existing broom entity PNG")
image=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7DAAAOwwHHb6hkAAAAB3RJTUUH3QsGEis4cR/5dQAAAixJREFUWMPllT9rFEEYxn8zO3vZXC4hwVvEYJArjAhqJEXAYBOxCSkFS8F8ABs7sfIbWBn8AjZaqdgEbEQrBSFgjKBgMAm3l5C721z29mZ2LKKHVrltdhDf7h0e5n14nvePALi5NGavzZVoJQbT1WAzhPLpdgx+ySM50Kz/kByHefA4FuQMce/OuO22MrS2BEOW05OC7TqkqUfJNzT3JcozjISKQXAPn+QjodZfdPtJPc0YU5K2yQh9SVNnAIwpSddoAk8ci8sbauKShzwZEA5pZoylHgsq45Ja2OPLjs/woSJqHqK1HQjH13wEZIYlaGn2Yg/ppfRaEA6nxG3BhDFsp5ZwHAbF5VagPCJAW0aylMaeh/I1W1sgvYxOLJAmZadtGRSXm8D2O0OiNQAtc+Ttbu/I0xO+JPv1Z1mJgXC5CdganKr4IDIuVj2iBpwZ8kgTydnpjHokae7DXlsPhON7wr8Xd29dsasry9ZFbbG6smw3G1H/4fb956JIAtK1+hIgrIyyttEgrIwWTkA9W/14NGblEq8/fCuewI3rM/zZA4VbsNmI+vI7sWBto0Gnk/LyzWcnCqjF+fN/PTx6+r74KUiShCRxs0LVq7ef+kmnk/5/FijA6Rj2LRhWPrutg+L3wOL8eRZmaxzqHktXz7m5BVHc5sJ0lShuu70FTlbx3OVJyuUSC7M1FmZrxSswVQ2ZqoYkSUIQBG56AHBSHEC53AF9C37fAVcqOI2f1i1Dzqc5Iy4AAAAASUVORK5CYII=",validate=True)
if image[:8]!=b"\x89PNG\r\n\x1a\n":raise RuntimeError("Original public broom PNG invalid")
if not texture.exists():texture.write_bytes(image)
# Register item in Creative with a 16x16 vanilla-like wand/broom
# symbol as temporary item sprite. Original public ItemMagicBroom does
# not contain an item PNG; its 3D world model is the historical mesh.
model=asset/"models/item/magic_broom.json"
model.parent.mkdir(parents=True,exist_ok=True)
if model.exists():
 existing_model=json.loads(model.read_text(encoding="utf-8"))
 if not isinstance(existing_model,dict) or not isinstance(existing_model.get("parent"),str):
  raise RuntimeError("CP12 invalid existing broom item model")
 print("CP12 preserving existing broom item model")
else:
 model.write_text(json.dumps({"parent":"minecraft:item/generated",
     "textures":{"layer0":"arsmagicalegacy:item/magic_broom"}},indent=2)+"\n",encoding="utf-8")
w=h=16
rows=[]
for y in range(h):
 row=bytearray((0,))
 for x in range(w):
    # slim oak handle and bristles angled toward bottom right
    if 3<=x<=5 and 2<=y<=12:rgba=(128,86,47,255)
    elif 3<=x<=5 and y==1:rgba=(185,145,84,255)
    elif 4<=x<=11 and y>=11 and (x+y<=24):rgba=(162,120,63,255)
    elif 3<=x<=12 and y>=13:rgba=(201,158,92,255)
    else:rgba=(0,0,0,0)
    row+=bytes(rgba)
 rows.append(bytes(row))
def chunk(t,d):return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
icon=(b"\x89PNG\r\n\x1a\n"
  +chunk(b"IHDR",struct.pack(">2I5B",w,h,8,6,0,0,0))
  +chunk(b"IDAT",zlib.compress(b"".join(rows)))
  +chunk(b"IEND",b""))
p=asset/"textures/item/magic_broom.png"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():
 if not p.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
  raise RuntimeError("CP12 invalid existing broom item PNG")
 print("CP12 preserving existing broom item PNG")
else:
 p.write_bytes(icon)

for lang,itemName in (("en_us","Magic Broom"),("de_de","Magischer Besen")):
 p=asset/"lang"/(lang+".json")
 d=json.loads(p.read_text(encoding="utf-8"))
 d["entity.arsmagicalegacy.magic_broom"]=itemName
 d["item.arsmagicalegacy.magic_broom"]=itemName
 d["tooltip.arsmagicalegacy.magic_broom"]="Binds to a chest and collects dropped items" if lang=="en_us" else "An eine Kiste binden, um Gegenstände einzusammeln"
 p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.216")!=1:raise RuntimeError("CP12 v2.17 requires v2.16")
props.write_text(s.replace("mod_version=1.5.0-restored.216","mod_version=1.5.0-restored.217"),encoding="utf-8")
print("CP12 v2.17 actual 10-slot Magic Broom autonomous pickup/chest deposit with NBT/persistent owner, public original broom texture and 3D model; unbuilt")
