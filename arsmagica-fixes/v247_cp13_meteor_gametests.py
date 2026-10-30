#!/usr/bin/env python3
"""CP13 v2.47: Four actual server-main Forge GameTest definitions for
original Moonstone nighttime gate, 12000-48000 tick timer persistence,
and existing static moonstone configured feature.
No GameTestServer execution is claimed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v247_cp13_meteor_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13MeteorGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 meteor GameTest duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.level.meteorite.EclipseNightMeteorCycle;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP13MeteorGameTests {
    @GameTest(template="empty",batch="eclipse_cp13_meteors")
    public static void originalMeteorNightWindowExactBoundaries(GameTestHelper h){
        if(EclipseNightMeteorCycle.originalNight(14500)
            ||!EclipseNightMeteorCycle.originalNight(14501)
            ||!EclipseNightMeteorCycle.originalNight(21499)
            ||EclipseNightMeteorCycle.originalNight(21500)
            ||EclipseNightMeteorCycle.originalNight(12500)){
            h.fail("Original 14500 < night < 21500 meteor window changed");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_meteors")
    public static void originalMoonstoneMeteorCooldownBounds(GameTestHelper h){
        var state=new EclipseNightMeteorCycle.CycleData();
        state.schedule(1000L,RandomSource.create(317));
        long delta=state.nextAttempt()-1000L;
        if(delta<12000L||delta>=48000L){
            h.fail("Moonstone meteor must be scheduled 12000..47999 ticks");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_meteors")
    public static void meteorCooldownSurvivesServerSaveLoad(GameTestHelper h){
        var state=new EclipseNightMeteorCycle.CycleData();
        state.schedule(20000,RandomSource.create(2));
        CompoundTag saved=state.save(new CompoundTag());
        var recovered=EclipseNightMeteorCycle.CycleData.load(saved);
        if(recovered.nextAttempt()!=state.nextAttempt()){
            h.fail("Moonstone meteor time reset after world restart");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_meteors")
    public static void meteorUsesTheExistingSingleConfiguredFeature(GameTestHelper h){
        var registry=h.getLevel().registryAccess().registryOrThrow(Registries.CONFIGURED_FEATURE);
        if(registry.get(new ResourceLocation("arsmagicalegacy","moonstone_meteorite"))==null){
            h.fail("Existing Forge Moonstone Meteorite feature missing");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.246")!=1:
 raise RuntimeError("CP13 v2.47 must follow v2.46")
p.write_text(s.replace("mod_version=1.5.0-restored.246",
                       "mod_version=1.5.0-restored.247"),encoding="utf-8")
print("CP13 v2.47 4 original Moonstone meteor GameTests defined, not executed; CP13 total 13")
