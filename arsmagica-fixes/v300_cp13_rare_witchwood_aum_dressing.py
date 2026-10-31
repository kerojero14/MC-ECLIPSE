#!/usr/bin/env python3
"""CP13 Päckchen 4 v3.00: conditionally dress successful rare giant
Witchwood with real Aum flowers. The original AM2WorldDecorator
conditionally generated Aum after its 1/35 WitchwoodTreeHuge attempt.

Reuse the existing configured giant tree and AUM Block; no duplicate
registrations or new flower biome-wide spawn rules. Keep all flower
writes in the current worldgen chunk to avoid neighbor chunk loading.
This is SOURCE code; Forge/client/worldgen tests remain for CP15.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:
 raise SystemExit("Usage: v300_cp13_rare_witchwood_aum_dressing.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
java=base/"common/level/EclipseRareWitchwoodAumFeature.java"
if java.exists():raise RuntimeError("CP13 Aum decorator feature already exists")
java.parent.mkdir(parents=True,exist_ok=True)
java.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.level;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

/** An Aum field is attempted ONLY after a huge Witchwood successfully
 * generates. Same-chunk checks prevent flower placement triggering
 * adjacent ungenerated chunks. Normal saplings/forest groves are
 * unaffected; they still use the unmodified WitchwoodTree feature.
 */
public final class EclipseRareWitchwoodAumFeature
        extends Feature<NoneFeatureConfiguration> {
    public static final int ORIGINAL_RARITY=35;
    public static final int DECORATION_ATTEMPTS=64;
    private static final ResourceLocation GIANT_ID =
            new ResourceLocation("arsmagicalegacy","witchwood_tree");

    public EclipseRareWitchwoodAumFeature(){
        super(NoneFeatureConfiguration.CODEC);
    }
    @Override public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> ctx){
        WorldGenLevel world=ctx.level();
        BlockPos origin=ctx.origin();
        var registry=world.registryAccess()
                .registryOrThrow(Registries.CONFIGURED_FEATURE);
        ConfiguredFeature<?,?> giant=registry.get(GIANT_ID);
        if(giant==null || !giant.place(world,ctx.chunkGenerator(),ctx.random(),origin))
            return false;
        // No extra global Aum patches: this is a dressing pass around
        // this successfully generated 1/35 giant, as in the old decorator.
        final int chunkX=origin.getX()>>4,chunkZ=origin.getZ()>>4;
        BlockState flower=AMBlocks.AUM.get().defaultBlockState();
        for(int n=0;n<DECORATION_ATTEMPTS;n++){
            // Original 1.10.2 AM2FlowerGen bytecode: 64 attempts,
            // X/Z nextInt(8)-nextInt(8) and Y nextInt(4)-nextInt(4)
            // relative to the successful giant tree origin.
            int x=origin.getX()+ctx.random().nextInt(8)-ctx.random().nextInt(8);
            int y=origin.getY()+ctx.random().nextInt(4)-ctx.random().nextInt(4);
            int z=origin.getZ()+ctx.random().nextInt(8)-ctx.random().nextInt(8);
            if((x>>4)!=chunkX || (z>>4)!=chunkZ
               ||y<=world.getMinBuildHeight() || y>=world.getMaxBuildHeight())continue;
            BlockPos pos=new BlockPos(x,y,z);
            if(world.getBlockState(pos).isAir()
               &&flower.canSurvive(world,pos)
               &&world.getBlockEntity(pos)==null)
                world.setBlock(pos,flower,Block.UPDATE_CLIENTS);
        }
        return true;
    }
}
""",encoding="utf-8")
registry=base/"common/init/AMFeatures.java"
s=registry.read_text(encoding="utf-8")
anchor="    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.level.EclipseEssencePoolFeature> ESSENCE_POOL ="
if s.count(anchor)!=1:raise RuntimeError("CP13 Aum feature registration drift")
insert="""    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.level.EclipseRareWitchwoodAumFeature> RARE_WITCHWOOD_AUM =
        AMRegistries.FEATURES.register("rare_witchwood_aum",
            com.github.minecraftschurlimods.arsmagicalegacy.common.level.EclipseRareWitchwoodAumFeature::new);
"""
registry.write_text(s.replace(anchor,insert+anchor,1),encoding="utf-8")
data=root/"src/main/generated/data/arsmagicalegacy"
configured=data/"worldgen/configured_feature/witchwood_rare_giant_dressed.json"
if configured.exists():raise RuntimeError("Duplicate configured Giant+Aum worldgen")
configured.parent.mkdir(parents=True,exist_ok=True)
configured.write_text(json.dumps({
 "type":"arsmagicalegacy:rare_witchwood_aum","config":{}
},indent=2)+"\n",encoding="utf-8")
placed=data/"worldgen/placed_feature/witchwood_rare_giant.json"
original=json.loads(placed.read_text(encoding="utf-8"))
if original.get("feature")!="arsmagicalegacy:witchwood_tree" or original["placement"][0]!={"type":"minecraft:rarity_filter","chance":35}:
 raise RuntimeError("Original 1/35 giant Witchwood feature drift")
original["feature"]="arsmagicalegacy:witchwood_rare_giant_dressed"
placed.write_text(json.dumps(original,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.299")!=1:
 raise RuntimeError("CP13 v3.00 requires Paket 3 v2.99")
props.write_text(v.replace("mod_version=1.5.0-restored.299",
                           "mod_version=1.5.0-restored.300",1),encoding="utf-8")
print("CP13 v3.00: 1/35 rare huge Witchwood now attempts 64 historical Aum placements after successful tree (same-chunk only); Forge test pending")
