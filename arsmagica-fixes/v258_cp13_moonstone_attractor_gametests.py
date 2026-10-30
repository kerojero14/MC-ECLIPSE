#!/usr/bin/env python3
"""CP13 v2.58 — five actual Forge GameTests for the 1.10.2
Moonstone Attractor's power cost, timing, meteor target radii and
empty-Habitat/false-power rejection. These are test DEFINITIONS,
not evidence of a successful Forge game server.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v258_cp13_moonstone_attractor_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13MoonstoneAttractorGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 MoonstoneAttractor GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerExtraOperators;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerTiming;
import com.github.minecraftschurlimods.arsmagicalegacy.common.level.meteorite.EclipseMoonstoneAttractorNetwork;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.List;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP13MoonstoneAttractorGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);

    @GameTest(template="empty",batch="eclipse_cp13_moonstone_attractor")
    public static void moonstoneAttractorOriginalPaidTenEtherium(GameTestHelper h){
        if(EclipseFlickerExtraOperators.originalOperationCost(9)!=10){
            h.fail("MoonstoneAttractor original PowerPerOperation is ten");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_moonstone_attractor")
    public static void moonstoneAttractorOriginalHundredTickInterval(GameTestHelper h){
        if(EclipseFlickerTiming.interval(9,true,List.of())!=100){
            h.fail("MoonstoneAttractor original operation interval is 100");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_moonstone_attractor")
    public static void original128BlockAttractorRange(GameTestHelper h){
        if(EclipseMoonstoneAttractorNetwork.ORIGINAL_RANGE_SQUARED!=16384L){
            h.fail("Original MoonstoneAttractor reach is 128 blocks");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_moonstone_attractor")
    public static void originalMeteorLandingNarrowingFrom64To4(GameTestHelper h){
        if(EclipseMoonstoneAttractorNetwork.landingSpan(null)!=64
           ||EclipseMoonstoneAttractorNetwork.landingSpan(P)!=4){
            h.fail("Original meteor landing spans must be 64 and 4");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_moonstone_attractor")
    public static void emptyHabitatCannotCreateFreeMeteorAttractor(GameTestHelper h){
        h.setBlock(P,AMBlocks.FLICKER_HABITAT.get());
        BlockPos at=h.absolutePos(P);
        if(EclipseMoonstoneAttractorNetwork.configured(h.getLevel(),at)){
            h.fail("Habitat with no physical Focus should not be attractor");
            return;
        }
        EclipseMoonstoneAttractorNetwork.pulse(h.getLevel(),at);
        if(EclipseMoonstoneAttractorNetwork.configured(h.getLevel(),at)){
            h.fail("Empty Habitat became powered after no-cost pulse");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
version=root/"gradle.properties";s=version.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.257")!=1:
 raise RuntimeError("v2.58 follows v2.57")
version.write_text(s.replace("mod_version=1.5.0-restored.257",
                             "mod_version=1.5.0-restored.258"),encoding="utf-8")
print("CP13 v2.58: 5 Forge GameTests for real paid moonstone attractor, total CP13 36, NONE executed")
