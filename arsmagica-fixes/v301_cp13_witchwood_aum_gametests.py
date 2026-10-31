#!/usr/bin/env python3
"""CP13 v3.01: three real Forge registry/flower survival GameTests for
the rare giant Witchwood conditional-Aum decoration. Defined but not
run; the full worldgen frequency requires CP15 fresh-chunk sampling.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v301_cp13_witchwood_aum_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13GiantAumGameTests.java"
if p.exists():raise RuntimeError("CP13 Giant Aum GameTests duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.level.EclipseRareWitchwoodAumFeature;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP13GiantAumGameTests {
    private static final BlockPos TEST_POS=new BlockPos(2,2,2);

    @GameTest(template="empty",batch="eclipse_cp13_aum")
    public static void conditionalAumFeatureIsActuallyRegistered(GameTestHelper h){
        var configured=h.getLevel().registryAccess()
            .registryOrThrow(Registries.CONFIGURED_FEATURE)
            .get(new ResourceLocation("arsmagicalegacy","witchwood_rare_giant_dressed"));
        if(configured==null ||
            !(configured.feature() instanceof EclipseRareWitchwoodAumFeature)){
            h.fail("Rare Witchwood+Aum uses wrong or missing worldgen Feature");
            return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp13_aum")
    public static void rareTreeAndOriginalWoodlandRemainDiscoverable(GameTestHelper h){
        var registry=h.getLevel().registryAccess()
            .registryOrThrow(Registries.PLACED_FEATURE);
        for(String name:new String[]{"witchwood_rare_giant",
                "witchwood_grove","witchwood_forest_trees"}){
            if(registry.get(new ResourceLocation("arsmagicalegacy",name))==null){
                h.fail("Missing Witchwood placed feature "+name);return;
            }
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp13_aum")
    public static void originalAumPlantSurvivesOnNaturalGrass(GameTestHelper h){
        h.setBlock(TEST_POS.below(),Blocks.GRASS_BLOCK);
        h.setBlock(TEST_POS,Blocks.AIR);
        if(!AMBlocks.AUM.get().defaultBlockState()
                .canSurvive(h.getLevel(),h.absolutePos(TEST_POS))){
            h.fail("Original Aum could not survive on normal grass ground");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";v=p.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.300")!=1:
 raise RuntimeError("CP13 v3.01 must follow v3.00")
p.write_text(v.replace("mod_version=1.5.0-restored.300",
                       "mod_version=1.5.0-restored.301",1),encoding="utf-8")
print("CP13 v3.01: 3 new Forge GameTests defined (45 total), none executed")
