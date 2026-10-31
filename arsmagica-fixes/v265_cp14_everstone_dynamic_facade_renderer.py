#!/usr/bin/env python3
"""CP14 v2.65 – TRUE BlockEntityRenderer for Everstone facades.
Until this patch the server had real persisted 1.20.1 facade states,
but the client always showed the ORIGINAL Everstone cube. Render the
chosen safe BlockState as a baked block model in the world; suppress
only the default model while facade=true, avoiding z-fighting.

Source state is validated by existing CP12 BlockEntity code:
reject air, blocks with BlockEntity, and self-reference.
The client renderer consumes only the server-synced facade NBT; no
capabilities or inventory are simulated, and the original solid/
phased collision logic is untouched.

Forge 47/1.20.1 BlockEntityRenderer and BlockRenderDispatcher API
checked against official Forge docs. Compile/runtime UNVERIFIED.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v265_cp14_everstone_real_facade_renderer.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(path,old,new):
 p=base/path;text=p.read_text(encoding="utf-8")
 if text.count(old)!=1:raise RuntimeError("CP14 v2.65 anchor drift "+str(p)+repr(old[:100]))
 p.write_text(text.replace(old,new,1),encoding="utf-8")
def create(path,source):
 p=base/path;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP14 BER duplicate "+str(p))
 p.write_text(source,encoding="utf-8")

create("client/renderer/block/EclipseEverstoneBER.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.block;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlockEntity;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.world.level.block.state.BlockState;

/** Visual-only client facade for Everstone.
 * The actual collision/redstone/network state remains completely
 * server-owned in the existing EclipseEverstoneBlockEntity.
 *
 * Do not render BE-bearing, air or self-reference facade states.
 * A suppressed original cube is replaced by the exact baked model
 * for the arbitrary *safe* facade BlockState (stair/slab/stone).
 */
public final class EclipseEverstoneBER implements BlockEntityRenderer<EclipseEverstoneBlockEntity>{
    public EclipseEverstoneBER(BlockEntityRendererProvider.Context context){}
    public static boolean validFacade(BlockState state){
        return state!=null&&!state.isAir()&&!state.hasBlockEntity()
            &&!(state.getBlock() instanceof EclipseEverstoneBlock);
    }
    @Override public void render(EclipseEverstoneBlockEntity be,float partialTicks,
                                 PoseStack pose,MultiBufferSource buffers,
                                 int packedLight,int overlay){
        BlockState facade=be.facade();
        if(!validFacade(facade))return;
        pose.pushPose();
        Minecraft.getInstance().getBlockRenderer()
            .renderSingleBlock(facade,pose,buffers,packedLight,overlay);
        pose.popPose();
    }
}
""")
patch("common/block/everstone/EclipseEverstoneBlock.java",
 '''    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}''',
 '''    // CP14 facade BER supplies the selected BAKED block; drawing the
    // normal Everstone cube as well would cause visible z-fighting.
    // No facade: retain the original Everstone item/block texture.
    @Override public RenderShape getRenderShape(BlockState state){
        return state.getValue(HAS_FACADE)?RenderShape.INVISIBLE:RenderShape.MODEL;
    }''')
patch("client/ClientInit.java",
 '''        event.registerBlockEntityRenderer(AMBlockEntities.BLACK_AUREM.get(), BlackAuremBER::new);''',
 '''        event.registerBlockEntityRenderer(AMBlockEntities.BLACK_AUREM.get(), BlackAuremBER::new);
        event.registerBlockEntityRenderer(AMBlockEntities.EVERSTONE.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.client.renderer.block.EclipseEverstoneBER::new);''')
# This is a render-only change. Keep original block flags/collision.
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.264")!=1:
 raise RuntimeError("CP14 v2.65 must follow v2.64")
props.write_text(v.replace("mod_version=1.5.0-restored.264",
                            "mod_version=1.5.0-restored.265"),encoding="utf-8")
print("CP14 v2.65 Everstone dynamic facade renderer, no duplicate model, no server behavior change")
