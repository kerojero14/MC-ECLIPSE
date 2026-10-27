#!/usr/bin/env python3
"""CP6 v1.15: genuine registered Flicker entity, affinity Jar and rendering.

Historical 1.10.2 source: EntityFlicker, ItemFlickerJar,
FlickerGenerationPool (50/25/5 weights). Java 17 / Forge 1.20.1.

The entity and jar are registered on the existing AMRegistries DeferredRegisters;
no unregistered Forge objects, no client-side jar mutation, no invented affinities.
"""
from pathlib import Path
import json
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v115_cp6_real_flickers_and_jars.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def write(path, code):
    dest=base/path
    if dest.exists():
        raise RuntimeError("v1.15 would overwrite an existing source "+str(dest))
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(code,encoding="utf-8")
def patch(path, old, new):
    p=base/path
    value=p.read_text(encoding="utf-8")
    if value.count(old)!=1:
        raise RuntimeError("v1.15 source drift in "+str(p)+": "+repr(old[:100]))
    p.write_text(value.replace(old,new,1),encoding="utf-8")

write("common/entity/flicker/EclipseFlickerAffinity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker;

import net.minecraft.util.RandomSource;

/** Values/weights decompiled from 1.10.2 FlickerGenerationPool.
 * The empty Jar has no affinity. Stable strings replace unstable numeric
 * registry indices in Forge 1.20.1 ItemStack NBT.
 */
public final class EclipseFlickerAffinity {
    private EclipseFlickerAffinity() {}
    public static final String[] NAMES = {
        "air","arcane","earth","ender","fire",
        "ice","life","lightning","nature","water"
    };
    public static final int[] WEIGHTS = {50,25,50,5,50,25,5,25,25,50};
    public static final int TOTAL_WEIGHT=310;

    public static boolean valid(String affinity) {
        if (affinity==null) return false;
        for(String key:NAMES) if(key.equals(affinity))return true;
        return false;
    }
    public static int index(String affinity) {
        for(int i=0;i<NAMES.length;i++)
            if(NAMES[i].equals(affinity))return i;
        return -1;
    }
    public static String fromIndex(int id) {
        return id>=0 && id<NAMES.length ? NAMES[id] : "air";
    }
    public static String weighted(RandomSource random) {
        int weight=random.nextInt(TOTAL_WEIGHT);
        for(int i=0;i<WEIGHTS.length;i++){
            weight-=WEIGHTS[i];
            if(weight<0)return NAMES[i];
        }
        return "water";
    }
}
""")

write("common/item/EclipseFlickerJarItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerAffinity;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Historical AM2 empty/filled Flicker Jar, now with stable string NBT.
 * Only a captured Flicker can produce a filled Jar in Survival.
 */
public final class EclipseFlickerJarItem extends Item {
    private static final String AFFINITY="eclipse_flicker_affinity";
    public EclipseFlickerJarItem(){super(new Item.Properties().stacksTo(64));}
    public static boolean isJar(ItemStack stack){
        return !stack.isEmpty() && stack.getItem() instanceof EclipseFlickerJarItem;
    }
    public static String affinity(ItemStack jar){
        if(!isJar(jar) || !jar.hasTag())return "none";
        String value=jar.getTag().getString(AFFINITY);
        return EclipseFlickerAffinity.valid(value)?value:"none";
    }
    public static boolean isEmptyJar(ItemStack stack){
        return isJar(stack) && "none".equals(affinity(stack));
    }
    public static ItemStack filled(Item item,String affinity){
        if(!(item instanceof EclipseFlickerJarItem) ||
           !EclipseFlickerAffinity.valid(affinity))return ItemStack.EMPTY;
        ItemStack stack=new ItemStack(item);
        stack.getOrCreateTag().putString(AFFINITY,affinity);
        return stack;
    }
    @Override
    public Component getName(ItemStack stack){
        String affinity=affinity(stack);
        return "none".equals(affinity)
            ? Component.translatable("item.arsmagicalegacy.flicker_jar")
            : Component.translatable("item.arsmagicalegacy.flicker_jar")
                .append(Component.literal(" ("+affinity+")"));
    }
    @Override
    public void appendHoverText(ItemStack stack,@Nullable Level level,
                                List<Component> lines,TooltipFlag flags){
        lines.add(Component.literal("Flicker: "+affinity(stack)));
    }
}
""")

write("common/entity/flicker/EclipseFlickerEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ambient.AmbientCreature;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.network.NetworkHooks;

/** Affinity-aware, moving and captureable Flicker. Server owns movement,
 * NBT, interaction and item transfer. Clients only receive synced type.
 * The original evasive flight animation is a later renderer-fidelity gate.
 */
public final class EclipseFlickerEntity extends AmbientCreature {
    private static final EntityDataAccessor<String> TYPE=
        SynchedEntityData.defineId(EclipseFlickerEntity.class,EntityDataSerializers.STRING);
    private int wanderCooldown;
    public EclipseFlickerEntity(EntityType<? extends AmbientCreature> type,Level level){
        super(type,level);
        setNoGravity(true);
    }
    public static AttributeSupplier.Builder createAttributes(){
        return AmbientCreature.createMobAttributes()
                .add(Attributes.MAX_HEALTH,6.0D)
                .add(Attributes.MOVEMENT_SPEED,0.28D)
                .add(Attributes.FOLLOW_RANGE,16.0D);
    }
    @Override protected void defineSynchedData(){
        super.defineSynchedData();
        entityData.define(TYPE,"air");
    }
    public String getFlickerAffinity(){return entityData.get(TYPE);}
    public void setFlickerAffinity(String affinity){
        if(EclipseFlickerAffinity.valid(affinity))
            entityData.set(TYPE,affinity);
    }
    @Override protected void addAdditionalSaveData(CompoundTag tag){
        super.addAdditionalSaveData(tag);
        tag.putString("flickerType",getFlickerAffinity());
    }
    @Override protected void readAdditionalSaveData(CompoundTag tag){
        super.readAdditionalSaveData(tag);
        setFlickerAffinity(tag.getString("flickerType"));
    }
    @Override public void aiStep(){
        super.aiStep();
        setNoGravity(true);
        if(level().isClientSide)return;
        if(--wanderCooldown<=0){
            wanderCooldown=20+random.nextInt(40);
            Vec3 next=new Vec3((random.nextDouble()-.5)*.21,
                    (random.nextDouble()-.5)*.16,
                    (random.nextDouble()-.5)*.21);
            if(level().noCollision(this,getBoundingBox().move(next.scale(4))))
                setDeltaMovement(next);
            else setDeltaMovement(getDeltaMovement().scale(-.4));
        }
        setDeltaMovement(getDeltaMovement().scale(.96));
        if(onGround())setDeltaMovement(getDeltaMovement().add(0,.05,0));
    }
    @Override protected InteractionResult mobInteract(Player player,InteractionHand hand){
        ItemStack held=player.getItemInHand(hand);
        if(!EclipseFlickerJarItem.isEmptyJar(held))return InteractionResult.PASS;
        if(level().isClientSide)return InteractionResult.SUCCESS;
        ItemStack filled=EclipseFlickerJarItem.filled(
                AMItems.ECLIPSE_FLICKER_JAR.get(),getFlickerAffinity());
        if(filled.isEmpty())return InteractionResult.FAIL;
        if(!player.getAbilities().instabuild)held.shrink(1);
        player.getInventory().placeItemBackInInventory(filled);
        discard();
        return InteractionResult.CONSUME;
    }
    @Override public Packet<ClientGamePacketListener> getAddEntityPacket(){
        return NetworkHooks.getEntitySpawningPacket(this);
    }
}
""")

write("client/renderer/entity/EclipseFlickerRenderer.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerAffinity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;

/** Visible textured 3D-world sprite of the real entity, tinted by affinity.
 * Visual base is a vanilla magic-dust sprite until original pixel art is
 * checked into the repository; no invisible placeholder renderer.
 */
public final class EclipseFlickerRenderer extends EntityRenderer<EclipseFlickerEntity> {
    private static final ResourceLocation TEXTURE=
        new ResourceLocation("minecraft","textures/item/glowstone_dust.png");
    public EclipseFlickerRenderer(EntityRendererProvider.Context context){super(context);}
    @Override public ResourceLocation getTextureLocation(EclipseFlickerEntity entity){
        return TEXTURE;
    }
    @Override public void render(EclipseFlickerEntity entity,float yaw,float partialTick,
                                  PoseStack pose,MultiBufferSource buffers,int light){
        int idx=EclipseFlickerAffinity.index(entity.getFlickerAffinity());
        int[] shades={0xdddde7,0xb935cd,0x61330b,0x3f043d,0xef260b,
                0xd3e8fc,0x34e122,0xdece19,0x228718,0x0b5cef};
        int rgb=idx>=0?shades[idx]:0xffffff;
        int red=(rgb>>16)&255,green=(rgb>>8)&255,blue=rgb&255;
        pose.pushPose();
        pose.translate(0,.25+Math.sin((entity.tickCount+partialTick)*.12)*.08,0);
        pose.mulPose(entityRenderDispatcher.cameraOrientation());
        pose.scale(.6f,.6f,.6f);
        VertexConsumer consumer=buffers.getBuffer(RenderType.entityTranslucent(TEXTURE));
        var matrix=pose.last();
        quadVertex(consumer,matrix,-.5f,-.5f,0,1,red,green,blue,light);
        quadVertex(consumer,matrix,.5f,-.5f,1,1,red,green,blue,light);
        quadVertex(consumer,matrix,.5f,.5f,1,0,red,green,blue,light);
        quadVertex(consumer,matrix,-.5f,.5f,0,0,red,green,blue,light);
        pose.popPose();
        super.render(entity,yaw,partialTick,pose,buffers,light);
    }
    private static void quadVertex(VertexConsumer consumer,PoseStack.Pose matrix,
            float x,float y,float u,float v,int r,int g,int b,int light){
        consumer.vertex(matrix.pose(),x,y,0).color(r,g,b,255).uv(u,v)
                .overlayCoords(OverlayTexture.NO_OVERLAY).uv2(light)
                .normal(matrix.normal(),0,0,1).endVertex();
    }
}
""")

patch("common/init/AMItems.java",
      "    RegistryObject<InfinityOrbItem>              INFINITY_ORB",
      "    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem> ECLIPSE_FLICKER_JAR = ITEMS.register(\"flicker_jar\", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem::new);\n    RegistryObject<InfinityOrbItem>              INFINITY_ORB")
patch("common/init/AMEntities.java",
      "    RegistryObject<EntityType<Projectile>>        PROJECTILE",
      '    RegistryObject<EntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerEntity>> ECLIPSE_FLICKER = ENTITY_TYPES.register("flicker", () -> EntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerEntity::new, MobCategory.AMBIENT).sized(0.45F,0.5F).clientTrackingRange(8).build("flicker"));\n    RegistryObject<EntityType<Projectile>>        PROJECTILE')
patch("common/handler/EventHandler.java",
      "        event.put(AMEntities.DRYAD.get(), Dryad.createAttributes().build());",
      "        event.put(AMEntities.DRYAD.get(), Dryad.createAttributes().build());\n        event.put(AMEntities.ECLIPSE_FLICKER.get(), com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerEntity.createAttributes().build());")
patch("client/ClientInit.java",
      "        event.registerEntityRenderer(AMEntities.DRYAD.get(), DryadRenderer::new);",
      "        event.registerEntityRenderer(AMEntities.DRYAD.get(), DryadRenderer::new);\n        event.registerEntityRenderer(AMEntities.ECLIPSE_FLICKER.get(), com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity.EclipseFlickerRenderer::new);")

itemmodel=root/"src/main/resources/assets/arsmagicalegacy/models/item/flicker_jar.json"
itemmodel.parent.mkdir(parents=True,exist_ok=True)
if itemmodel.exists():raise RuntimeError("flicker_jar model already exists")
itemmodel.write_text(json.dumps({"parent":"minecraft:item/generated",
    "textures":{"layer0":"minecraft:item/glass_bottle","layer1":"minecraft:item/glowstone_dust"}},indent=2)+"\n",encoding="utf-8")
lang=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
labels=json.loads(lang.read_text(encoding="utf-8"))
labels["item.arsmagicalegacy.flicker_jar"]="Flicker Jar"
labels["entity.arsmagicalegacy.flicker"]="Flicker"
lang.write_text(json.dumps(labels,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.114")!=1:
    raise RuntimeError("v1.15 must follow CP6 v1.14")
props.write_text(v.replace("mod_version=1.5.0-restored.114",
    "mod_version=1.5.0-restored.115"),encoding="utf-8")
print("PASS v1.15: Flicker entity/renderer, ten weighted affinities, tagged Jar, registered item/entity/attributes/render; no Forge runtime claim")
