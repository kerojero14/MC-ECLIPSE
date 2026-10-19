package com.eclipse.client;

import com.eclipse.EclipseMod;
import com.eclipse.entity.EclipseElite;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelLayerLocation;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;

/** All six elites have distinct baked 3D accessories, on top of their individually drawn skins. */
public final class EclipseEliteModel extends HumanoidModel<EclipseElite> {
    public static final ModelLayerLocation LAYER = new ModelLayerLocation(
            new ResourceLocation(EclipseMod.MODID, "elite_guardians"), "main");
    private final ModelPart[] features = new ModelPart[6];

    public EclipseEliteModel(ModelPart root) {
        super(root);
        ModelPart body = root.getChild("body");
        ModelPart head = root.getChild("head");
        features[0] = head.getChild("thorn_antlers");
        features[1] = body.getChild("deep_fins");
        features[2] = body.getChild("frost_spires");
        features[3] = head.getChild("mirror_prisms");
        features[4] = body.getChild("scarlet_petals");
        features[5] = body.getChild("ash_furnace");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = HumanoidModel.createMesh(CubeDeformation.NONE, 0);
        PartDefinition root = mesh.getRoot();
        PartDefinition head = root.getChild("head");
        PartDefinition body = root.getChild("body");

        head.addOrReplaceChild("thorn_antlers",CubeListBuilder.create()
                .texOffs(0,0).addBox(-7,-15,0,2,9,2)
                .texOffs(0,0).addBox(5,-15,0,2,9,2)
                .texOffs(0,0).addBox(-9,-13,0,4,2,2)
                .texOffs(0,0).addBox(5,-13,0,4,2,2),PartPose.ZERO);
        body.addOrReplaceChild("deep_fins",CubeListBuilder.create()
                .texOffs(0,0).addBox(-13,-8,3,8,17,1)
                .texOffs(0,0).addBox(5,-8,3,8,17,1)
                .texOffs(0,0).addBox(-4,7,3,8,10,1),PartPose.ZERO);
        body.addOrReplaceChild("frost_spires",CubeListBuilder.create()
                .texOffs(0,0).addBox(-11,-13,-2,6,14,6)
                .texOffs(0,0).addBox(5,-13,-2,6,14,6)
                .texOffs(0,0).addBox(-3,-17,3,6,10,4),PartPose.ZERO);
        head.addOrReplaceChild("mirror_prisms",CubeListBuilder.create()
                .texOffs(0,0).addBox(-9,-12,-1,4,5,3)
                .texOffs(0,0).addBox(5,-12,-1,4,5,3)
                .texOffs(0,0).addBox(-2,-15,-2,4,7,4),PartPose.ZERO);
        body.addOrReplaceChild("scarlet_petals",CubeListBuilder.create()
                .texOffs(0,0).addBox(-14,-10,3,10,15,1)
                .texOffs(0,0).addBox(4,-10,3,10,15,1)
                .texOffs(0,0).addBox(-4,-16,3,8,7,1),PartPose.ZERO);
        body.addOrReplaceChild("ash_furnace",CubeListBuilder.create()
                .texOffs(0,0).addBox(-7,-8,-6,14,16,4)
                .texOffs(0,0).addBox(-11,-8,-2,5,11,7)
                .texOffs(0,0).addBox(6,-8,-2,5,11,7),PartPose.ZERO);
        return LayerDefinition.create(mesh,64,64);
    }

    @Override public void setupAnim(EclipseElite entity,float limbSwing,float limbSwingAmount,
                                     float age,float yaw,float pitch) {
        super.setupAnim(entity,limbSwing,limbSwingAmount,age,yaw,pitch);
        int selected=entity.kind().ordinal();
        for(int i=0;i<features.length;i++) {
            ModelPart part=features[i];
            part.visible=(i==selected);
            part.xRot=0;part.yRot=0;part.zRot=0;
        }
        float cycle=Mth.sin(age*.1f);
        switch (selected) {
            case 0 -> { features[0].zRot=cycle*.09f; head.yRot += cycle*.05f; }
            case 1 -> { features[1].yRot=cycle*.22f; leftArm.zRot+=cycle*.16f; }
            case 2 -> { features[2].xRot=cycle*.07f; body.xRot += .06f; }
            case 3 -> { features[3].yRot=age*.025f; head.zRot+=cycle*.06f; }
            case 4 -> { features[4].zRot=cycle*.21f; rightArm.zRot-=cycle*.14f; }
            case 5 -> { features[5].xRot=cycle*.04f; rightArm.xRot-=.22f; leftArm.xRot-=.22f; }
            default -> {}
        }
        if (entity.hurtTime>0) {
            head.xRot += .18f;
            body.xRot += .11f;
        }
    }
}
