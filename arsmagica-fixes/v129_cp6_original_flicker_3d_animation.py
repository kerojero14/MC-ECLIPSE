#!/usr/bin/env python3
"""CP6 v1.29: original seven-part 3D Flicker body model and smooth animation.

Based on javap ModelFlicker/RenderFlicker from user's 1.10.2 AM2 JAR:
64x32 atlas, Body(3x3x3), Head(5x4x5), arms(1x4x1),
LegBase(1x2x1), two horns(1x2x1), affinity color tint.
Restores a genuine model instead of the v1.15 camera-facing billboard.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v129_cp6_original_flicker_3d_animation.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
model=base/"client/model/entity/EclipseFlickerModel.java"
if model.exists():raise RuntimeError("v129 would overwrite Flicker model")
model.parent.mkdir(parents=True,exist_ok=True)
model.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.model.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerAffinity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerEntity;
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
import net.minecraft.util.Mth;

/** AM2 original 64x32 texture atlas & seven genuine cuboid pieces.
 * Adds a smooth idle/flying/fleeing pose without GL state mutation,
 * using the standard 1.20.1 ModelPart vertex buffer pipeline.
 */
public final class EclipseFlickerModel extends EntityModel<EclipseFlickerEntity> {
    public static final ModelLayerLocation LAYER_LOCATION=
        new ModelLayerLocation(new ResourceLocation("arsmagicalegacy","flicker"),"main");
    private final ModelPart root,body,head,leftArm,rightArm,legs,leftHorn,rightHorn;
    private float tintRed=1f,tintGreen=1f,tintBlue=1f;
    public EclipseFlickerModel(ModelPart root){
        this.root=root;
        body=root.getChild("body");
        head=root.getChild("head");
        rightArm=root.getChild("right_arm");
        leftArm=root.getChild("left_arm");
        legs=root.getChild("leg_base");
        rightHorn=root.getChild("right_horn");
        leftHorn=root.getChild("left_horn");
    }
    public static LayerDefinition createBodyLayer(){
        MeshDefinition mesh=new MeshDefinition();
        PartDefinition r=mesh.getRoot();
        r.addOrReplaceChild("body",CubeListBuilder.create().texOffs(0,0)
            .addBox(-1.5f,0f,-1.5f,3f,3f,3f),PartPose.offset(1.5f,10f,1.5f));
        r.addOrReplaceChild("head",CubeListBuilder.create().texOffs(0,0)
            .addBox(0f,0f,0f,5f,4f,5f),PartPose.offset(-1f,6f,-1f));
        r.addOrReplaceChild("right_arm",CubeListBuilder.create().texOffs(0,10)
            .addBox(-.5f,0f,-.5f,1f,4f,1f),
            PartPose.offsetAndRotation(-.5f,10f,1.5f,0,0,.2602503f));
        r.addOrReplaceChild("left_arm",CubeListBuilder.create().texOffs(5,10)
            .addBox(-.5f,0f,-.5f,1f,4f,1f),
            PartPose.offsetAndRotation(3.5f,10f,1.5f,0,0,-.2230717f));
        r.addOrReplaceChild("leg_base",CubeListBuilder.create().texOffs(21,0)
            .addBox(-.5f,3f,-.5f,1f,2f,1f),PartPose.offset(1.5f,10f,1.5f));
        r.addOrReplaceChild("left_horn",CubeListBuilder.create().texOffs(10,10)
            .addBox(0,0,0,1f,2f,1f),PartPose.offset(4f,5f,1f));
        r.addOrReplaceChild("right_horn",CubeListBuilder.create().texOffs(10,10)
            .addBox(0,0,0,1f,2f,1f),PartPose.offset(-2f,5f,1f));
        return LayerDefinition.create(mesh,64,32);
    }
    @Override public void setupAnim(EclipseFlickerEntity entity,float limbSwing,
          float limbSwingAmount,float ageInTicks,float netHeadYaw,float headPitch){
        float flutter=Mth.sin(ageInTicks*.33f);
        float bob=Mth.sin(ageInTicks*.11f)*.55f;
        body.y=10f+bob;
        head.y=6f+bob;
        legs.y=10f+bob;
        leftHorn.y=5f+bob;
        rightHorn.y=5f+bob;
        rightArm.y=10f+bob;
        leftArm.y=10f+bob;
        float flick=entity.isFleeing()?1.7f:1f;
        rightArm.zRot=.2602503f+flutter*.24f*flick;
        leftArm.zRot=-.2230717f-flutter*.24f*flick;
        head.xRot=(float)Math.toRadians(Mth.clamp(headPitch,-70,70));
        head.yRot=(float)Math.toRadians(Mth.clamp(netHeadYaw,-25,25));
        leftHorn.zRot=Mth.sin(ageInTicks*.21f)*.035f;
        rightHorn.zRot=-leftHorn.zRot;
        if(entity.flightStyle()==1) {
            rightArm.xRot=-.12f;leftArm.xRot=-.12f;
        } else if(entity.flightStyle()==2){
            rightArm.xRot=.12f;leftArm.xRot=.12f;
        }else{rightArm.xRot=0;leftArm.xRot=0;}
        int color=EclipseFlickerAffinity.color(entity.getFlickerAffinity());
        tintRed=((color>>16)&255)/255f;
        tintGreen=((color>>8)&255)/255f;
        tintBlue=(color&255)/255f;
    }
    @Override public void renderToBuffer(PoseStack matrices,VertexConsumer buffer,
             int packedLight,int packedOverlay,float red,float green,float blue,float alpha){
        // All seven original geometry parts inherit the same affinity tint.
        root.render(matrices,buffer,packedLight,packedOverlay,
            red*tintRed,green*tintGreen,blue*tintBlue,alpha);
    }
}
""",encoding="utf-8")
renderer=base/"client/renderer/entity/EclipseFlickerRenderer.java"
s=renderer.read_text(encoding="utf-8")
if "class EclipseFlickerRenderer extends EntityRenderer<EclipseFlickerEntity>" not in s:
    raise RuntimeError("CP6 v129 expected v115/v121 billboard renderer")
renderer.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.client.model.entity.EclipseFlickerModel;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.ResourceLocation;

/** True seven-part original AM2 3D model, world-animated, with original
 * 64x32 skin and inherited AM2 affinity tint from EclipseFlickerModel.
 */
public final class EclipseFlickerRenderer
        extends MobRenderer<EclipseFlickerEntity,EclipseFlickerModel> {
    private static final ResourceLocation SKIN=
        new ResourceLocation("arsmagicalegacy","textures/entity/flicker.png");
    public EclipseFlickerRenderer(EntityRendererProvider.Context context){
        super(context,new EclipseFlickerModel(context.bakeLayer(
            EclipseFlickerModel.LAYER_LOCATION)),.35f);
    }
    @Override protected void scale(EclipseFlickerEntity entity,
              PoseStack pose,float partialTick){
        pose.scale(.5f,.5f,.5f); // original GL11.glScalef(.5,.5,.5)
    }
    @Override public ResourceLocation getTextureLocation(EclipseFlickerEntity entity){
        return SKIN;
    }
}
""",encoding="utf-8")
client=base/"client/ClientInit.java";s=client.read_text(encoding="utf-8")
needle="        event.registerLayerDefinition(DryadModel.LAYER_LOCATION, DryadModel::createBodyLayer);"
replacement="""        event.registerLayerDefinition(
            com.github.minecraftschurlimods.arsmagicalegacy.client.model.entity.EclipseFlickerModel.LAYER_LOCATION,
            com.github.minecraftschurlimods.arsmagicalegacy.client.model.entity.EclipseFlickerModel::createBodyLayer);
"""+needle
if s.count(needle)!=1:raise RuntimeError("CP6 v129 missing client LayerDefinition anchor")
client.write_text(s.replace(needle,replacement,1),encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.128")!=1:raise RuntimeError("CP6 v129 requires v128")
props.write_text(v.replace("mod_version=1.5.0-restored.128",
                            "mod_version=1.5.0-restored.129"),encoding="utf-8")
print("CP6 v129: model layer 7 true 3D parts, original atlas, limb/hover/pitch/flight/flee animations, registration in ClientInit")
