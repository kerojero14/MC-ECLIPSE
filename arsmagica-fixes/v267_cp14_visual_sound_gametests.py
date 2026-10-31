#!/usr/bin/env python3
"""CP14 v2.67: five actual, server-discoverable Forge GameTests for
the new Astral/Everstone audiovisual registration, facade model-state
selection, and original four-slot Rune+Focus machinery.
The UI rendering itself requires a real CLIENT screenshot/smoke test:
a dedicated GameTestServer cannot prove pixel alignment.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v267_cp14_visual_sound_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP14VisualSoundGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP14 GameTest duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.RenderShape;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP14VisualSoundGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    @GameTest(template="empty",batch="eclipse_cp14")
    public static void originalAstralMachineSoundEventsRegistered(GameTestHelper h){
        if(AMSounds.ASTRAL_BARRIER_ACTIVATE.get()==null
           ||AMSounds.ASTRAL_BARRIER_REJECT.get()==null){
            h.fail("Astral Barrier activation/rejection SoundEvent not registered");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14")
    public static void originalEverstoneReconstructionEventRegistered(GameTestHelper h){
        if(AMSounds.EVERSTONE_RECONSTRUCT.get()==null){
            h.fail("Everstone reconstruction SoundEvent missing");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14")
    public static void everstoneOriginalTextureOnlyWithoutCamouflage(GameTestHelper h){
        var state=AMBlocks.EVERSTONE.get().defaultBlockState();
        if(state.getRenderShape()!=RenderShape.MODEL){
            h.fail("Non-disguised Everstone must still render original model");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14")
    public static void disguisedEverstoneDefersToBlockEntityRenderer(GameTestHelper h){
        var state=AMBlocks.EVERSTONE.get().defaultBlockState()
             .setValue(EclipseEverstoneBlock.HAS_FACADE,true);
        if(state.getRenderShape()!=RenderShape.INVISIBLE){
            h.fail("Facade block draws old cube and creates z-fighting");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp14")
    public static void astralBarrierOriginalThreeGhostRunesOneRealFocus(GameTestHelper h){
        h.setBlock(P,AMBlocks.ASTRAL_BARRIER.get());
        var be=(EclipseAstralBarrierBlockEntity)h.getBlockEntity(P);
        if(be==null||be.slots().getSlots()!=4){
            h.fail("Original Astral Barrier 3 ghost runes + 1 Focus not present");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.266")!=1:
 raise RuntimeError("v2.67 after v2.66")
props.write_text(s.replace("mod_version=1.5.0-restored.266",
                           "mod_version=1.5.0-restored.267"),encoding="utf-8")
print("CP14 v2.67: 5 Forge GameTests declared; screenshot and client visuals must still be tested manually")
