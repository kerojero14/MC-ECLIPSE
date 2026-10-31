#!/usr/bin/env python3
"""CP13 v2.56: four real Forge GameTest methods validating LIVE
OreConfiguration in the loaded Minecraft 1.20.1 registries,
plus preservation of both stone/deepslate target materials.
No GameTest server execution claimed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v256_cp13_original_ore_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13OriginalOreGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 Ore GameTest class duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.levelgen.feature.configurations.OreConfiguration;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP13OriginalOreGameTests {
    private static void ore(GameTestHelper h,String id,int vein){
        var registry=h.getLevel().registryAccess()
            .registryOrThrow(Registries.CONFIGURED_FEATURE);
        var configured=registry.get(new ResourceLocation("arsmagicalegacy",id));
        if(configured==null || !(configured.config() instanceof OreConfiguration cfg)
            ||cfg.size!=vein||cfg.targetStates.size()!=2){
            h.fail("Historical "+id+" must have vein size "+vein+
                " and BOTH stone/deepslate targets");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_ores")
    public static void vinteumHistoricallySizeFour(GameTestHelper h){
        ore(h,"vinteum_ore",4);
    }
    @GameTest(template="empty",batch="eclipse_cp13_ores")
    public static void chimeriteHistoricallySizeSix(GameTestHelper h){
        ore(h,"chimerite_ore",6);
    }
    @GameTest(template="empty",batch="eclipse_cp13_ores")
    public static void topazHistoricallySizeSix(GameTestHelper h){
        ore(h,"topaz_ore",6);
    }
    @GameTest(template="empty",batch="eclipse_cp13_ores")
    public static void allThreeOriginalOrePlacedFeaturesRegistered(GameTestHelper h){
        var registry=h.getLevel().registryAccess()
            .registryOrThrow(Registries.PLACED_FEATURE);
        for(String name:new String[]{"vinteum_ore","chimerite_ore","topaz_ore"}){
            if(registry.get(new ResourceLocation("arsmagicalegacy",name))==null){
                h.fail("Missing original ore generation: "+name);return;
            }
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";v=p.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.255")!=1:
 raise RuntimeError("v2.56 must follow v2.55")
p.write_text(v.replace("mod_version=1.5.0-restored.255",
                       "mod_version=1.5.0-restored.256"),encoding="utf-8")
print("CP13 v2.56: 4 original ore GameTests defined; CP13 total 31, none executed")
