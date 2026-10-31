#!/usr/bin/env python3
"""CP6 v1.32 six Forge GameTest cases: 13 historical masks, special effects,
AI sync/affinity serialization and batch eligibility. Test sources only.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v132_cp6_ai_affinity_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP6FinalAIAndAffinityGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP6 AI tests already generated")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerAffinityRules;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerExtraOperators;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerAffinity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FarmBlock;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.List;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP6FinalAIAndAffinityGameTests {
    private static final BlockPos POS=new BlockPos(2,2,2);

    @GameTest(template="empty",batch="eclipse_cp6_ai_affinity")
    public static void originalThirteenAffinityMasksArePresent(GameTestHelper h){
        String[][] expected={
            {"air"},{"fire","lightning"},{"air","arcane"},{"fire","life"},
            {"air","ender"},{"nature","lightning"},{"water","nature"},
            {"earth","ice"},{"water"},{"lightning","arcane","earth"},
            {"nature","water","life"},{"earth"},{"life"}
        };
        for(int i=0;i<expected.length;i++){
            if(!EclipseFlickerAffinityRules.mask(i).equals(List.of(expected[i]))){
                h.fail("Original Flicker operator mask drift mode "+i);return;
            }
        }
        if(!EclipseFlickerAffinityRules.mask(13).isEmpty() ||
           !EclipseFlickerAffinityRules.mask(-1).isEmpty()){
            h.fail("Unknown mode exposed an affinity mask");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_ai_affinity")
    public static void iceJarAddsExactlyOneContainmentRadius(GameTestHelper h){
        if(EclipseFlickerAffinityRules.containmentRadius(List.of())!=6
           ||EclipseFlickerAffinityRules.containmentRadius(List.of("ice"))!=7
           ||EclipseFlickerAffinityRules.containmentRadius(List.of("ice","ice"))!=8
           ||EclipseFlickerAffinityRules.containmentRadius(List.of("life"))!=6){
            h.fail("Historical ICE Containment radius effect absent");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_ai_affinity")
    public static void waterJarTriggersGentleRainsInNaturesBounty(GameTestHelper h){
        h.setBlock(POS.below(),Blocks.FARMLAND.defaultBlockState()
            .setValue(FarmBlock.MOISTURE,0));
        var origin=h.absolutePos(POS);
        EclipseFlickerExtraOperators.tick(h.getLevel(),origin,10,List.of("water"));
        if(h.getBlockState(POS.below()).getValue(FarmBlock.MOISTURE)!=7){
            h.fail("WATER Jar must give Nature's Bounty the Gentle Rains bonus");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_ai_affinity")
    public static void arcaneJarPreservesOriginalTransportBatchCalculation(GameTestHelper h){
        if(EclipseFlickerAffinityRules.itemTransportBatch(List.of())!=1
          ||EclipseFlickerAffinityRules.itemTransportBatch(List.of("arcane"))!=33
          ||EclipseFlickerAffinityRules.itemTransportBatch(List.of("arcane","arcane"))!=65){
            h.fail("AM2 Item Transport ARCANE +32 per Jar count drift");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_ai_affinity")
    public static void flickerAffinityAndFlightStateSurviveNbt(GameTestHelper h){
        EclipseFlickerEntity entity=AMEntities.ECLIPSE_FLICKER.get().create(h.getLevel());
        if(entity==null){h.fail("Failed to construct registered Flicker");return;}
        entity.moveTo(h.absolutePos(POS).getX()+.5,
                h.absolutePos(POS).getY()+1.5,
                h.absolutePos(POS).getZ()+.5,0,0);
        entity.setFlickerAffinity("lightning");
        CompoundTag saved=new CompoundTag();
        entity.saveWithoutId(saved);
        var reloaded=AMEntities.ECLIPSE_FLICKER.get().create(h.getLevel());
        if(reloaded==null){h.fail("Could not create reloaded Flicker");return;}
        reloaded.load(saved);
        if(!"lightning".equals(reloaded.getFlickerAffinity())
          ||reloaded.isFleeing() ||reloaded.flightStyle()<0){
            h.fail("Saved Flicker lost legitimate synced affinity or flight state");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp6_ai_affinity")
    public static void invalidFlickerAffinityDoesNotCorruptSyncedType(GameTestHelper h){
        var entity=AMEntities.ECLIPSE_FLICKER.get().create(h.getLevel());
        if(entity==null){h.fail("Missing Flicker entity");return;}
        entity.setFlickerAffinity("life");
        entity.setFlickerAffinity("not_an_affinity");
        if(!"life".equals(entity.getFlickerAffinity()) ||
           EclipseFlickerAffinity.color("life")!=0x34e122){
            h.fail("Invalid affinity corrupted synced Flicker data");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.131")!=1:raise RuntimeError("CP6 v1.32 follows v1.31")
props.write_text(s.replace("mod_version=1.5.0-restored.131",
                            "mod_version=1.5.0-restored.132"),encoding="utf-8")
print("CP6 v132: 6 additional Forge GameTests staged (40 total), covering masks, Ice, Water, Arcane math and Flicker AI/NBT")
