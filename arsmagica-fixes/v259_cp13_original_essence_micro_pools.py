#!/usr/bin/env python3
"""CP13 v2.59: original AM2PoolGen small 2x2 Liquid Essence pools
(AM2WorldDecorator: 1-in-25 per Overworld chunk), separate from
the 1-in-4 LARGE biome lakes added in v253.

Original 1.10.2 AM2PoolGen checks 2x2 terrain, bottom support and
no occupied headroom before replacing four surface blocks with
Liquid Essence. Modern 1.20.1 adaptation checks ALL four cells,
natural grass/dirt surface, air above, opaque support, no BE, stays
within one chunk to prevent cross-chunk worldgen recursion. NO
duplicate Liquid Essence block/Fluid registrations.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v259_cp13_original_essence_micro_pools.py upstream")
root=Path(sys.argv[1]);pkg="com/github/minecraftschurlimods/arsmagicalegacy"
base=root/"src/main/java"/pkg
feature=base/"common/level/EclipseEssencePoolFeature.java"
feature.parent.mkdir(parents=True,exist_ok=True)
if feature.exists():raise RuntimeError("Essence Pool Feature duplicate")
feature.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.level;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

/** Original AM2PoolGen: tiny 2x2 Liquid Essence sources, one trial
 * per 25 chunks. Checks all four surface cells BEFORE mutation.
 */
public final class EclipseEssencePoolFeature extends Feature<NoneFeatureConfiguration>{
    public static final int ORIGINAL_CHUNK_CHANCE=25;
    public EclipseEssencePoolFeature(){super(NoneFeatureConfiguration.CODEC);}
    @Override public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> ctx){
        WorldGenLevel level=ctx.level();
        BlockPos surface=ctx.origin().below();
        // Keep writes in this one worldgen chunk (no adjacent gen).
        int localX=surface.getX()&15,localZ=surface.getZ()&15;
        if(localX<1||localZ<1)return false;
        BlockPos[] footprint={
            surface,surface.west(),surface.north(),surface.north().west()
        };
        for(BlockPos target:footprint){
            if(target.getY()<=level.getMinBuildHeight()+1
                ||target.getY()>=level.getMaxBuildHeight()-2)return false;
            BlockState existing=level.getBlockState(target);
            if(!existing.is(Blocks.GRASS_BLOCK)&&!existing.is(Blocks.DIRT)
                &&!existing.is(Blocks.COARSE_DIRT)
                &&!existing.is(Blocks.PODZOL))return false;
            if(!level.getBlockState(target.above()).isAir())return false;
            if(!level.getBlockState(target.below()).isSolidRender(level,target.below()))
                return false;
            if(level.getBlockEntity(target)!=null)return false;
        }
        for(BlockPos target:footprint){
            level.setBlock(target,
                AMBlocks.LIQUID_ESSENCE.get().defaultBlockState(),
                Block.UPDATE_CLIENTS);
        }
        return true;
    }
}
""",encoding="utf-8")
p=base/"common/init/AMFeatures.java"
s=p.read_text(encoding="utf-8")
old='''    RegistryObject<MeteoriteFeature>   METEORITE'''
new='''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.level.EclipseEssencePoolFeature> ESSENCE_POOL =
        AMRegistries.FEATURES.register("essence_pool",
            com.github.minecraftschurlimods.arsmagicalegacy.common.level.EclipseEssencePoolFeature::new);
    RegistryObject<MeteoriteFeature>   METEORITE'''
if s.count(old)!=1:raise RuntimeError("CP13 AMFeatures registration anchor drift")
p.write_text(s.replace(old,new,1),encoding="utf-8")
data=root/"src/main/generated/data/arsmagicalegacy"
def create(relative,body):
 path=data/relative;path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():raise RuntimeError("CP13 original micro-pool data collision "+relative)
 path.write_text(json.dumps(body,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
create("worldgen/configured_feature/essence_pool.json",{
 "type":"arsmagicalegacy:essence_pool","config":{}
})
create("worldgen/placed_feature/essence_pool.json",{
 "feature":"arsmagicalegacy:essence_pool",
 "placement":[
  {"type":"minecraft:rarity_filter","chance":25},
  {"type":"minecraft:in_square"},
  {"type":"minecraft:heightmap","heightmap":"WORLD_SURFACE_WG"},
  {"type":"minecraft:biome"}
 ]})
create("forge/biome_modifier/essence_pool.json",{
 "type":"forge:add_features",
 "biomes":"#minecraft:is_overworld",
 "features":"arsmagicalegacy:essence_pool",
 "step":"lakes"
})
p=root/"gradle.properties";v=p.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.258")!=1:
 raise RuntimeError("v2.59 requires v2.58")
p.write_text(v.replace("mod_version=1.5.0-restored.258",
                      "mod_version=1.5.0-restored.259"),encoding="utf-8")
print("CP13 v2.59: 1/25 natural 2x2 Liquid Essence pools, no duplicate block and safe entire-footprint pre-check; SOURCE ONLY")
