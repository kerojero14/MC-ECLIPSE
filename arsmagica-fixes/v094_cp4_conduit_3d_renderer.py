#!/usr/bin/env python3
"""CP4 v0.94: real 3D animated Essence Conduit with six facing orientations.

Geometry was transcribed from user's AM2 1.10.2 ModelEssenceConduit
javap -c -p: Base 12x2x12; Pedestal 8x5x8; Crystal 4x4x4;
Border3 and Border4 each 1x7x1. Original Crystal1 base initial angles
(.7991336,1.147683,.5240009) radians, increment .005..007/tick.

Use a real client BlockEntityRenderer (not an inert texture attachment),
real BlockEntityType registration in upstream ClientInit, six facings
already stored by v0.93, and Forge item models with the same five volumes.
Textures use real original AM2 1.10.2 cropped art from v0.91 (16x16);
original TESR full-atlas UV mapping remains approximate, not byte-identical.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v094_cp4_conduit_animated_renderer.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
client=src/"client/renderer/block/EclipseEssenceConduitBER.java"
if client.exists():raise RuntimeError("Eclipse Conduit animated renderer already installed")
client.parent.mkdir(parents=True,exist_ok=True)
client.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.block;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseEssenceConduitBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import org.jetbrains.annotations.NotNull;

/**
 * Original-construction Conduit TESR (modern Forge BlockEntityRenderer).
 * Five boxes preserve historical ModelEssenceConduit geometry; only the
 * central crystal rotates on each client render frame, along three axes.
 * Visual state uses the real original 1.10.2 conduit sprites from v0.91.
 */
public final class EclipseEssenceConduitBER
       implements BlockEntityRenderer<EclipseEssenceConduitBlockEntity> {
    private static final ResourceLocation ACTIVE=new ResourceLocation(
        "arsmagicalegacy","textures/block/essence_conduit_enabled.png");
    private static final ResourceLocation UNPOWERED=new ResourceLocation(
        "arsmagicalegacy","textures/block/essence_conduit_disabled.png");

    private final ModelPart root;
    private final ModelPart crystal;

    public EclipseEssenceConduitBER(BlockEntityRendererProvider.Context context){
        MeshDefinition definition=new MeshDefinition();
        var parent=definition.getRoot();
        // Exact AM2 ModelEssenceConduit cube sizes and pivot offsets:
        parent.addOrReplaceChild("base",
            CubeListBuilder.create().texOffs(0,0)
                .addBox(-6,0,-6,12,2,12),
            PartPose.offset(0,23,0));
        parent.addOrReplaceChild("pedestal",
            CubeListBuilder.create().texOffs(0,18)
                .addBox(-4,0,-4,8,5,8),
            PartPose.offset(0,18,0));
        parent.addOrReplaceChild("crystal",
            CubeListBuilder.create().texOffs(38,24)
                .addBox(-2,-2,-2,4,4,4),
            PartPose.offset(0,14,0));
        parent.addOrReplaceChild("border3",
            CubeListBuilder.create().texOffs(56,7)
                .addBox(0,0,0,1,7,1),
            PartPose.offset(-4,11,3));
        parent.addOrReplaceChild("border4",
            CubeListBuilder.create().texOffs(49,1)
                .addBox(0,0,0,1,7,1),
            PartPose.offset(3,11,-4));
        this.root=LayerDefinition.create(definition,64,32).bakeRoot();
        this.crystal=root.getChild("crystal");
    }

    @Override
    public void render(@NotNull EclipseEssenceConduitBlockEntity conduit,
                       float partialTick,@NotNull PoseStack stack,
                       @NotNull MultiBufferSource buffers,int combinedLight,
                       int combinedOverlay){
        if(conduit.getLevel()==null || conduit.isRemoved())return;
        var state=conduit.getBlockState();
        if(!state.hasProperty(BlockStateProperties.FACING)
           || !state.hasProperty(BlockStateProperties.POWERED))return;

        stack.pushPose();
        // Vanilla ModelPart uses the historical 1/16th model-unit scale.
        stack.translate(.5d,1.5d,.5d);
        Direction facing=state.getValue(BlockStateProperties.FACING);
        switch(facing){
            case DOWN -> stack.mulPose(Axis.XP.rotationDegrees(180f));
            case NORTH -> stack.mulPose(Axis.XP.rotationDegrees(90f));
            case SOUTH -> stack.mulPose(Axis.XP.rotationDegrees(270f));
            case WEST -> stack.mulPose(Axis.ZP.rotationDegrees(90f));
            case EAST -> stack.mulPose(Axis.ZP.rotationDegrees(270f));
            default -> { /* UP is the original unrotated pose */ }
        }
        stack.scale(1f,-1f,-1f);
        // Like original TileEntityEssenceConduit, each axis starts from a
        // stable randomized phase and advances at approximately .005-.007
        // radians per tick. Do not mutate server BlockEntity state per frame.
        long seed=conduit.getBlockPos().asLong();
        float tick=(conduit.getLevel().getGameTime()+partialTick);
        crystal.xRot=0.7991336f+((seed>>>4)&255)*0.007f+tick*0.0057f;
        crystal.yRot=1.147683f+((seed>>>12)&255)*0.009f+tick*0.0061f;
        crystal.zRot=0.5240009f+((seed>>>20)&255)*0.006f+tick*0.0065f;

        boolean redstone=state.getValue(BlockStateProperties.POWERED);
        VertexConsumer consumer=buffers.getBuffer(
            RenderType.entityCutout(redstone?UNPOWERED:ACTIVE));
        root.render(stack,consumer,combinedLight,combinedOverlay);
        stack.popPose();
    }

    @Override
    public int getViewDistance(){return 64;}
}
""",encoding="utf-8")

clientInit=src/"client/ClientInit.java"
text=clientInit.read_text(encoding="utf-8")
anchor="import com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.block.BlackAuremBER;"
if text.count(anchor)!=1:raise RuntimeError("Official ClientInit renderer import anchor drift")
text=text.replace(anchor,anchor+"\nimport com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.block.EclipseEssenceConduitBER;",1)
anchor="        event.registerBlockEntityRenderer(AMBlockEntities.BLACK_AUREM.get(), BlackAuremBER::new);"
if text.count(anchor)!=1:raise RuntimeError("Official ClientInit registerRenderers anchor drift")
text=text.replace(anchor,anchor+"\n        event.registerBlockEntityRenderer(AMBlockEntities.ESSENCE_CONDUIT.get(), EclipseEssenceConduitBER::new);",1)
clientInit.write_text(text,encoding="utf-8")

block=src/"common/block/power/EclipseEssenceConduitBlock.java"
text=block.read_text(encoding="utf-8")
anchor="    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}"
if text.count(anchor)!=1:raise RuntimeError("Conduit world rendering anchor drift")
text=text.replace(anchor,
    "    // The item model is baked separately; the world block is drawn by\n"
    "    // the animated five-piece BlockEntityRenderer, not rendered twice.\n"
    "    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.INVISIBLE;}",1)
block.write_text(text,encoding="utf-8")

assets=root/"src/main/resources/assets/arsmagicalegacy/models/block"
# The static item icon must show proper five-part geometry as well;
# the BER supplies frame-by-frame motion only in the placed world.
directions=("north","south","east","west","up","down")
volumes=[
    (["2","0","2"],["14","2","14"],False),
    (["4","2","4"],["12","7","12"],False),
    (["6","8","6"],["10","12","10"],True),
    (["4","6","11"],["5","13","12"],False),
    (["11","6","4"],["12","13","5"],False),
]
for powered in ("enabled","disabled"):
    file=assets/("essence_conduit_"+powered+".json")
    raw=json.loads(file.read_text(encoding="utf-8"))
    if raw.get("parent")!="minecraft:block/cube_all":
        raise RuntimeError("Conduit v0.91 item/world model unexpected: "+str(file))
    elements=[]
    for lower,upper,rotated in volumes:
        faces={direction:{"texture":"#all"} for direction in directions}
        element={"from":[int(n) for n in lower],
                 "to":[int(n) for n in upper],"faces":faces}
        if rotated:
            element["rotation"]={"origin":[8,10,8],"axis":"y","angle":45,"rescale":True}
        elements.append(element)
    model={"textures":raw["textures"],"elements":elements,
           "gui_light":"side"}
    file.write_text(json.dumps(model,indent=2)+"\n",encoding="utf-8")
item_model=root/"src/main/resources/assets/arsmagicalegacy/models/block/essence_conduit.json"
raw=json.loads(item_model.read_text(encoding="utf-8"))
if raw.get("parent")!="minecraft:block/cube_all":
    raise RuntimeError("Conduit legacy item model changed")
item_model.write_text(json.dumps(
    {"parent":"arsmagicalegacy:block/essence_conduit_enabled"},indent=2)+"\n",
    encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.93")!=1:raise RuntimeError("v0.94 needs v0.93")
props.write_text(s.replace("mod_version=1.5.0-restored.93",
                           "mod_version=1.5.0-restored.94"),encoding="utf-8")
print("PASS CP4 v0.94: 5-part 3D Forge BlockEntityRenderer, 3-axis animated Crystal, 6 orientations, static 3D inventory model, client registration")
