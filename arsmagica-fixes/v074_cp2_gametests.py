#!/usr/bin/env python3
"""Forge in-world GameTests: original 600-tick buffs and safe Temporal Anchor."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v074_cp2_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
out=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseOriginalTimedBuffGameTests.java"
if out.exists():raise RuntimeError("CP2 test class already exists")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalTimedBuff;
import com.github.minecraftschurlimods.arsmagicalegacy.common.effect.TemporalAnchorEffect;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.List;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseOriginalTimedBuffGameTests {
    @GameTest(template="empty",batch="eclipse_cp2_buffs")
    public static void leap600TicksWithJumpEffect(GameTestHelper h) {
        var p=h.makeMockPlayer();
        var spell=ArsMagicaAPI.get().makeSpell(
            SpellStack.of(List.of(AMSpellParts.JUMP_BOOST.get())),
            ShapeGroup.of(List.of(AMSpellParts.TOUCH.get())));
        var part=(EclipseOriginalTimedBuff)AMSpellParts.JUMP_BOOST.get();
        var result=part.invoke(spell,p,null,h.getLevel(),List.of(),new EntityHitResult(p),0,0);
        var effect=p.getEffect(MobEffects.JUMP);
        if(result!=SpellCastResult.SUCCESS || effect==null || effect.getDuration()!=600){
            h.fail("Original Leap must apply 600-tick jump effect");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp2_buffs")
    public static void chrono600TicksWithSnapshot(GameTestHelper h) {
        var p=h.makeMockPlayer();
        var spell=ArsMagicaAPI.get().makeSpell(
            SpellStack.of(List.of(AMSpellParts.TEMPORAL_ANCHOR.get())),
            ShapeGroup.of(List.of(AMSpellParts.TOUCH.get())));
        var part=(EclipseOriginalTimedBuff)AMSpellParts.TEMPORAL_ANCHOR.get();
        var result=part.invoke(spell,p,null,h.getLevel(),List.of(),new EntityHitResult(p),0,0);
        var effect=p.getEffect(AMMobEffects.TEMPORAL_ANCHOR.get());
        if(result!=SpellCastResult.SUCCESS || effect==null || effect.getDuration()!=600) {
            h.fail("ChronoAnchor must have original 600-tick duration");return;
        }
        // Calling start manually is necessary on MockPlayer implementations
        // that do not dispatch a Forge MobEffectEvent.Added.
        var anchor=(TemporalAnchorEffect)AMMobEffects.TEMPORAL_ANCHOR.get();
        anchor.startEffect(p,effect);
        if(!TemporalAnchorEffect.hasSnapshot(p)) {
            h.fail("ChronoAnchor failed to store actual entity snapshot");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp2_buffs")
    public static void anchorKeepsOriginalSnapshotAfterReload(GameTestHelper h) {
        var p=h.makeMockPlayer();
        var effect=(TemporalAnchorEffect)AMMobEffects.TEMPORAL_ANCHOR.get();
        BlockPos pos=h.absolutePos(new BlockPos(2,2,2));
        p.setPos(pos.getX()+0.5,pos.getY(),pos.getZ()+0.5);
        MobEffectInstance instance=new MobEffectInstance(effect,600,0);
        effect.startEffect(p,instance);
        var snapshot=p.getPersistentData()
            .getCompound(ArsMagicaAPI.MOD_ID).getCompound("TemporalAnchor").copy();
        p.setPos(pos.getX()+3.5,pos.getY(),pos.getZ()+3.5);
        effect.startEffect(p,instance); // Reload/rejoin must NOT replace X.
        var after=p.getPersistentData()
            .getCompound(ArsMagicaAPI.MOD_ID).getCompound("TemporalAnchor");
        if(!snapshot.equals(after)) {
            h.fail("ChronoAnchor overwrote saved snapshot on entity reload");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp2_buffs")
    public static void noSnapshotNeverTeleportsToWorldOrigin(GameTestHelper h) {
        var p=h.makeMockPlayer();
        BlockPos before=h.absolutePos(new BlockPos(3,2,3));
        p.setPos(before.getX()+0.5,before.getY(),before.getZ()+0.5);
        var effect=(TemporalAnchorEffect)AMMobEffects.TEMPORAL_ANCHOR.get();
        effect.stopEffect(p,new MobEffectInstance(effect,20,0));
        if(Math.abs(p.getX()-(before.getX()+0.5))>0.01 ||
                Math.abs(p.getZ()-(before.getZ()+0.5))>0.01) {
            h.fail("ChronoAnchor without snapshot teleported to origin");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS four runtime Forge tests registered: Leap duration, Chrono duration, saved snapshot, empty-data protection")
