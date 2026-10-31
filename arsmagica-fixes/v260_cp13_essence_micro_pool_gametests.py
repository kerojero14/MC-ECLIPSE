#!/usr/bin/env python3
"""CP13 v2.60: Four Forge GameTests for 1/25 rarity original
Liquid Essence micro-pool feature registry and reuse of the
existing single Fluid Block. Test methods defined, not executed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v260_cp13_essence_micro_pool_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13OriginalPoolGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 OriginalPool GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.level.EclipseEssencePoolFeature;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMFeatures;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP13OriginalPoolGameTests {
    private static final ResourceLocation ID=
        new ResourceLocation("arsmagicalegacy","essence_pool");
    @GameTest(template="empty",batch="eclipse_cp13_pools")
    public static void originalMicroPoolRealRegisteredFeature(GameTestHelper h){
        if(!(AMFeatures.ESSENCE_POOL.get() instanceof EclipseEssencePoolFeature)){
            h.fail("Real original micro-pool Feature missing");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_pools")
    public static void originalMicroPoolConfiguredFeatureDataLoads(GameTestHelper h){
        var configured=h.getLevel().registryAccess()
            .registryOrThrow(Registries.CONFIGURED_FEATURE).get(ID);
        if(configured==null||configured.feature()!=AMFeatures.ESSENCE_POOL.get()){
            h.fail("Original micro-pool configured-feature ID missing");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_pools")
    public static void originalMicroPoolPlacedFeatureDataLoads(GameTestHelper h){
        var placed=h.getLevel().registryAccess()
            .registryOrThrow(Registries.PLACED_FEATURE).get(ID);
        if(placed==null){
            h.fail("Original micro-pool placed-feature ID missing");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_pools")
    public static void originalMicroPoolReusesExistingEssenceFluid(GameTestHelper h){
        if(AMBlocks.LIQUID_ESSENCE.get()==null
           ||EclipseEssencePoolFeature.ORIGINAL_CHUNK_CHANCE!=25){
            h.fail("Original 1/25 chance or single existing Essence liquid missing");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.259")!=1:
 raise RuntimeError("v2.60 after v2.59")
p.write_text(s.replace("mod_version=1.5.0-restored.259",
                       "mod_version=1.5.0-restored.260"),encoding="utf-8")
print("CP13 v2.60: four original EssencePool Forge GameTests declared, CP13 total 40, zero executed")
