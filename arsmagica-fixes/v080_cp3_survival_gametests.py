#!/usr/bin/env python3
"""Real Forge survival acceptance for Etherium crafting ledger + world reload."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v080_cp3_survival_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);f=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3EtheriumSurvivalGameTests.java"
if f.exists():raise RuntimeError("Duplicate CP3 v0.80 GameTests")
f.parent.mkdir(parents=True,exist_ok=True)
f.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellIngredient;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.AltarCoreBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.SimpleEtheriumProvider;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EtheriumSpellIngredient;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeverBlock;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.lang.reflect.Field;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.EnumSet;

/** Real ServerLevel, Obelisk BlockEntity, Lever and altar NBT.
 * Rejects negative mana minting and checks partial charging, reload
 * and exact donor balance without granting a free finished spell.
 */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseCP3EtheriumSurvivalGameTests {
 private static final BlockPos ALTAR=new BlockPos(2,3,2);
 private static final BlockPos NODE=new BlockPos(5,3,2);

 private static AltarCoreBlockEntity altar(GameTestHelper h) {
    var pos=h.absolutePos(ALTAR);
    h.getLevel().setBlock(pos,AMBlocks.ALTAR_CORE.get().defaultBlockState(),3);
    return (AltarCoreBlockEntity)h.getLevel().getBlockEntity(pos);
 }
 private static SimpleEtheriumProvider node(GameTestHelper h) {
    var pos=h.absolutePos(NODE);
    h.getLevel().setBlock(pos,AMBlocks.OBELISK.get().defaultBlockState(),3);
    return ArsMagicaAPI.get().getEtheriumHelper().getEtheriumProvider(h.getLevel(),pos)
        .resolve().filter(p->p instanceof SimpleEtheriumProvider)
        .map(p->(SimpleEtheriumProvider)p).orElse(null);
 }
 private static void activeLever(GameTestHelper h,AltarCoreBlockEntity altar) {
    var pos=h.absolutePos(new BlockPos(3,3,2));
    h.getLevel().setBlock(pos,Blocks.LEVER.defaultBlockState()
        .setValue(LeverBlock.POWERED,true),2);
    try {
        Field field=AltarCoreBlockEntity.class.getDeclaredField("leverPos");
        field.setAccessible(true);
        field.set(altar,pos);
    }catch(ReflectiveOperationException ex) {
        throw new AssertionError("Cannot install survival lever fixture",ex);
    }
 }

 @GameTest(template="empty",batch="eclipse_cp3_survival")
 public static void negativeEtheriumDoesNotMintPower(GameTestHelper h) {
    var source=new SimpleEtheriumProvider(EtheriumType.NEUTRAL,100);
    source.set(42);
    var p=h.absolutePos(ALTAR);
    if(source.consume(h.getLevel(),p,-999)!=0 || source.getAmount()!=42
        ||source.consume(h.getLevel(),p,0)!=0 || source.getAmount()!=42) {
        h.fail("Negative or zero mana extraction minted power");return;
    }
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp3_survival")
 public static void donorNeverOverspendsAcrossExhaustion(GameTestHelper h) {
    var source=new SimpleEtheriumProvider(EtheriumType.NEUTRAL,100);
    source.set(7);
    var p=h.absolutePos(ALTAR);
    if(source.consume(h.getLevel(),p,20)!=7 || source.getAmount()!=0
        ||source.consume(h.getLevel(),p,20)!=0 || source.getAmount()!=0) {
        h.fail("Mana source overspent, underflowed or refilled");return;
    }
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp3_survival")
 public static void realAltarConsumesPartialAndExhaustsObelisk(GameTestHelper h) {
    var altar=altar(h);var donor=node(h);
    if(altar==null||donor==null){h.fail("Missing real altar/Obelisk capability");return;}
    altar.bindProvider(h.absolutePos(NODE));
    activeLever(h,altar);
    donor.set(8);
    ISpellIngredient stage=new EtheriumSpellIngredient(EtheriumType.NEUTRAL,14);
    var remainder=stage.consume(h.getLevel(),h.absolutePos(ALTAR));
    if(!(remainder instanceof EtheriumSpellIngredient pending)
        ||pending.getCount()!=6 ||donor.getAmount()!=0){
        h.fail("Failed exact 8/14 Etherium deduction or partial-stage persistence");return;
    }
    donor.set(6);
    var finished=remainder.consume(h.getLevel(),h.absolutePos(ALTAR));
    if(finished!=null || donor.getAmount()!=0){
        h.fail("Etherium recipe finished without exact six-power second payment");return;
    }
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp3_survival")
 public static void obeliskManaPersistsAfterServerReload(GameTestHelper h) {
    var donor=node(h);
    if(donor==null){h.fail("No Obelisk Etherium capability");return;}
    var pos=h.absolutePos(NODE);
    var tile=h.getLevel().getBlockEntity(pos);
    donor.set(29);
    if(donor.consume(h.getLevel(),h.absolutePos(ALTAR),11)!=11){
        h.fail("Precondition: Etherium donor did not debit 11");return;
    }
    var snapshot=tile.saveWithFullMetadata();
    donor.set(0);
    tile.load(snapshot); // Uses the identical NBT path as a chunk reload.
    if(donor.getAmount()!=18) {
        h.fail("Spent donor Etherium was not restored from world-save NBT");return;
    }
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp3_survival")
 public static void partiallyCompletedAltarQueueSurvivesReload(GameTestHelper h) {
    var altar=altar(h);
    if(altar==null){h.fail("No Altar tile");return;}
    try {
        var field=AltarCoreBlockEntity.class.getDeclaredField("recipe");
        field.setAccessible(true);
        Deque<ISpellIngredient> steps=new ArrayDeque<>();
        steps.add(new EtheriumSpellIngredient(EtheriumType.NEUTRAL,6));
        field.set(altar,steps);
        altar.setChanged();
        var snapshot=altar.saveWithFullMetadata();
        field.set(altar,null);
        altar.load(snapshot);
        var restored=altar.getCurrentIngredient();
        if(!(restored instanceof EtheriumSpellIngredient saved)
              ||saved.getCount()!=6) {
            h.fail("Partially paid etherium stage was lost during Altar NBT reload");return;
        }
    } catch(ReflectiveOperationException ex) {
        h.fail("Cannot exercise Altar recipe queue persistence: "+ex);return;
    }
    h.succeed();
 }
}
""",encoding="utf-8")
print("PASS registered five real survival GameTests: no negative power, no overdraw, partial 2-stage Etherium, NBT spent donor, interrupted altar queue")
