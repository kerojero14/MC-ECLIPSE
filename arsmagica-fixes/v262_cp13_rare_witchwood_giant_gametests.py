#!/usr/bin/env python3
"""CP13 v2.62: two Forge GameTests verifying the original rare
Witchwood giant is actually registered and doesn't replace the
Witchwood Forest and normal grove worldgen. NOT executed yet.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v262_cp13_rare_witchwood_giant_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13RareWitchwoodGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 rare Witchwood GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP13RareWitchwoodGameTests {
    @GameTest(template="empty",batch="eclipse_cp13_rare_witchwood")
    public static void rareHugeWitchwoodUsesExistingConfiguredFeature(GameTestHelper h){
        var registered=h.getLevel().registryAccess().registryOrThrow(
            Registries.CONFIGURED_FEATURE);
        if(registered.get(new ResourceLocation(
            "arsmagicalegacy","witchwood_tree"))==null){
            h.fail("Original huge Witchwood tree source is missing");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_rare_witchwood")
    public static void rareGiantDoesNotRemoveModernForestAndGroves(GameTestHelper h){
        var placed=h.getLevel().registryAccess().registryOrThrow(
            Registries.PLACED_FEATURE);
        for(String id:new String[]{"witchwood_rare_giant","witchwood_grove",
                                   "witchwood_forest_trees"}){
            if(placed.get(new ResourceLocation("arsmagicalegacy",id))==null){
                h.fail("CP13 huge tree broke existing Witchwood feature "+id);
                return;
            }
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.261")!=1:
 raise RuntimeError("CP13 v2.62 follows v2.61")
p.write_text(s.replace("mod_version=1.5.0-restored.261",
                       "mod_version=1.5.0-restored.262"),encoding="utf-8")
print("CP13 v2.62 two rare giant Forge GameTests; CP13 total 42, none executed")
