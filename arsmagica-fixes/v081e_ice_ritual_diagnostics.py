#!/usr/bin/env python3
"""CP3 v0.81e: surface the real Ice Guardian ritual failure on the CI console.

The GameTest framework logs only the failing test NAME to Gradle stdout.
GitHub artifact quota is currently exhausted, hiding latest.log details.
This patch adds diagnostics only, no spawn, biome, inlay or ritual bypass.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v081e_ice_ritual_diagnostics.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java"
source=file.read_text(encoding="utf-8")
early='helper.fail("Ice Guardian test fixture has no matched supported iron ring before snow golem"'
late='if(ice.isEmpty()){'
if source.count(early)!=1 or source.count(late)!=1:
    raise RuntimeError("Ice Guardian test fixtures changed – inspect current runtime before diagnosing")
source=source.replace(early,'''System.err.println("CP3_ICE_DIAG before_snow: inlayPos="+inlayCenter
                +" center="+serverlevel.getBlockState(inlayCenter)
                +" north="+serverlevel.getBlockState(inlayCenter.north())
                +" northWest="+serverlevel.getBlockState(inlayCenter.north().west())
                +" east="+serverlevel.getBlockState(inlayCenter.east())
                +" south="+serverlevel.getBlockState(inlayCenter.south())
                +" biome="+serverlevel.getBiome(inlayCenter).unwrapKey()
                +" ringPattern="+ironRing.test(serverlevel,inlayCenter)
                +" ringExact="+com.github.minecraftschurlimods.arsmagicalegacy.common.ritual.requirement
                    .EclipseIceGuardianInlay.matches(serverlevel,inlayCenter));
            '''+early,1)
source=source.replace(late,'''if(ice.isEmpty()){
                System.err.println("CP3_ICE_DIAG after_snow: snowGolemCount="
                    +serverlevel.getEntitiesOfClass(net.minecraft.world.entity.animal.SnowGolem.class,
                        new net.minecraft.world.phys.AABB(anchor).inflate(9)).size()
                    +" centerBlock="+serverlevel.getBlockState(inlayCenter)
                    +" biome="+serverlevel.getBiome(anchor).unwrapKey()
                    +" originalColdTag="+serverlevel.getBiome(anchor).is(
                        net.minecraft.tags.TagKey.create(net.minecraft.core.registries.Registries.BIOME,
                        new net.minecraft.resources.ResourceLocation("arsmagicalegacy","original_ice_guardian_cold")))
                    +" ringAtOriginalAnchor="+com.github.minecraftschurlimods.arsmagicalegacy.common.ritual.requirement
                        .EclipseIceGuardianInlay.matches(serverlevel,inlayCenter)
                    +" ringAtEntity="+com.github.minecraftschurlimods.arsmagicalegacy.common.ritual.requirement
                        .EclipseIceGuardianInlay.matches(serverlevel,anchor)
                    +" mockPlayerDistance="+player.distanceToSqr(
                        anchor.getX()+0.5,anchor.getY()+0.5,anchor.getZ()+0.5));''',1)
file.write_text(source,encoding="utf-8")
print("PASS CP3 diagnostics instrument existing Ice Guardian GameTest only, no ritual or entity mechanics mutated")
