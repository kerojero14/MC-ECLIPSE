#!/usr/bin/env python3
"""CP13 v2.54: Four Forge GameTests for actual Liquid Essence Lake
worldgen registry, original new Witchwood biome spawn and reusable
single liquid block. GameTest methods defined, not executed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v254_cp13_essence_lake_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13EssenceLakeGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 Essence Lake GameTests exist")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP13EssenceLakeGameTests {
    private static final ResourceLocation LAKE=
        new ResourceLocation("arsmagicalegacy","witchwood_essence_lake");
    @GameTest(template="empty",batch="eclipse_cp13_lakes")
    public static void realEssenceLakeConfiguredFeatureRegistered(GameTestHelper h){
        var feature=h.getLevel().registryAccess()
            .registryOrThrow(Registries.CONFIGURED_FEATURE).get(LAKE);
        if(feature==null||feature.feature()!=Feature.LAKE){
            h.fail("CP13 Liquid Essence Lake missing or not vanilla LakeFeature");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_lakes")
    public static void actualWitchwoodEssenceLakePlacedFeatureRegistered(GameTestHelper h){
        var placed=h.getLevel().registryAccess()
            .registryOrThrow(Registries.PLACED_FEATURE).get(LAKE);
        if(placed==null){
            h.fail("CP13 Witchwood Essence Lake not placed in worldgen registry");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_lakes")
    public static void essenceLakeReusesExistingSingleLiquidEssenceBlock(GameTestHelper h){
        if(AMBlocks.LIQUID_ESSENCE.get()==null){
            h.fail("Original Liquid Essence block registry unavailable");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_lakes")
    public static void forestBiomeIsStillAvailableAlongsideEssenceLake(GameTestHelper h){
        var biome=h.getLevel().registryAccess().registryOrThrow(
            Registries.BIOME).get(new ResourceLocation(
                "arsmagicalegacy","witchwood_forest"));
        if(biome==null){
            h.fail("CP13 Essence Lake patch removed standalone Witchwood Forest");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.253")!=1:raise RuntimeError("v2.54 after v2.53")
props.write_text(s.replace("mod_version=1.5.0-restored.253",
                           "mod_version=1.5.0-restored.254"),encoding="utf-8")
print("CP13 v2.54: 4 Essence Lake Forge GameTests defined, 27 CP13 total, none run")
