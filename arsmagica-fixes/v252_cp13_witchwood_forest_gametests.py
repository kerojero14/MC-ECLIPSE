#!/usr/bin/env python3
"""CP13 v2.52 - six discoverable Forge 47 GameTests for actual
biome registry, original Wolf/Dryad 5/4 group weights, worldgen
feature data registry and optional TerraBlender region setup.
Java GameTests are defined, NOT executed on a Minecraft server.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v252_cp13_witchwood_forest_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13ForestBiomeGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 Forest GameTests already exist")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP13ForestBiomeGameTests {
    private static final ResourceLocation ID=
        new ResourceLocation("arsmagicalegacy","witchwood_forest");
    private static Biome forest(GameTestHelper helper){
        return helper.getLevel().registryAccess().registryOrThrow(
            Registries.BIOME).get(ID);
    }
    @GameTest(template="empty",batch="eclipse_cp13_forest")
    public static void customWitchwoodBiomeExistsInDynamicRegistry(GameTestHelper h){
        if(forest(h)==null){
            h.fail("Standalone Witchwood Forest datapack biome not loaded");
            return;
        }
        h.succeed();
    }
    private static boolean exactSpawn(Biome biome,EntityType<?> type){
        if(biome==null)return false;
        for(MobSpawnSettings.SpawnerData spawn:
            biome.getMobSettings().getMobs(MobCategory.CREATURE).unwrap()){
            if(spawn.type==type&&spawn.getWeight().asInt()==5
                &&spawn.minCount==4&&spawn.maxCount==4)return true;
        }
        return false;
    }
    @GameTest(template="empty",batch="eclipse_cp13_forest")
    public static void originalWolfPackIsExactlyWeightFiveFour(GameTestHelper h){
        if(!exactSpawn(forest(h),EntityType.WOLF)){
            h.fail("Original Witchwood Forest wolf weight 5, pack 4 missing");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_forest")
    public static void originalDryadPackIsExactlyWeightFiveFour(GameTestHelper h){
        if(!exactSpawn(forest(h),AMEntities.DRYAD.get())){
            h.fail("Original Witchwood Forest Dryad weight 5, pack 4 missing");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_forest")
    public static void witchwoodTreeFeaturesAreActuallyRegistered(GameTestHelper h){
        var configs=h.getLevel().registryAccess().registryOrThrow(
            Registries.CONFIGURED_FEATURE);
        var placed=h.getLevel().registryAccess().registryOrThrow(
            Registries.PLACED_FEATURE);
        for(String name:new String[]{"witchwood_small_tree",
                                      "witchwood_tree","witchwood_mixed_trees"}){
            if(configs.get(new ResourceLocation("arsmagicalegacy",name))==null){
                h.fail("Missing Witchwood configured feature "+name);return;
            }
        }
        if(placed.get(new ResourceLocation(
            "arsmagicalegacy","witchwood_forest_trees"))==null){
            h.fail("Missing natural Witchwood 10-tree/chunk placed feature");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_forest")
    public static void optionalTerraBlenderIsReallyRegisteredWhenInstalled(GameTestHelper h){
        if(net.minecraftforge.fml.ModList.get().isLoaded("terrablender") &&
           !com.github.minecraftschurlimods.arsmagicalegacy.common.level
             .EclipseWitchwoodForestIntegration.regionRegistered()){
            h.fail("TerraBlender loaded, but Witchwood climate region absent");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_forest")
    public static void overworldForestBiomeHasNormalRainfall(GameTestHelper h){
        Biome biome=forest(h);
        if(biome==null||!biome.hasPrecipitation()
            ||biome.getBaseTemperature()<0.4f){
            h.fail("Witchwood Forest weather or temperature was not loaded");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
integration=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/level/EclipseWitchwoodForestIntegration.java"
s=integration.read_text(encoding="utf-8")
old='''    public static void setup(FMLCommonSetupEvent event){
        event.enqueueWork(()->Regions.register(new EclipseWitchwoodForestRegion()));
    }'''
new='''    public static void setup(FMLCommonSetupEvent event){
        event.enqueueWork(()->Regions.register(new EclipseWitchwoodForestRegion()));
    }
    public static boolean regionRegistered(){
        return Regions.get(terrablender.api.RegionType.OVERWORLD).stream()
             .anyMatch(region->region.getName().equals(
                 new net.minecraft.resources.ResourceLocation(
                     "arsmagicalegacy","witchwood_overworld")));
    }'''
if s.count(old)!=1:raise RuntimeError("CP13 TerraBlender setup anchor moved")
integration.write_text(s.replace(old,new,1),encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.251")!=1:
 raise RuntimeError("CP13 v2.52 requires v2.51")
props.write_text(v.replace("mod_version=1.5.0-restored.251",
 "mod_version=1.5.0-restored.252"),encoding="utf-8")
print("CP13 v2.52 six Forge GameTests for true Witchwood Forest biome; 23 CP13 total, 0 actually run")
