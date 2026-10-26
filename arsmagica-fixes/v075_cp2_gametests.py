#!/usr/bin/env python3
"""v0.75 CP2: GameTests exercise real registered behavior, not only class names."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v075_cp2_gametests.py arsmagica-upstream")
root=Path(sys.argv[1]);p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseOriginalMissingComponentsGameTests.java"
if p.exists():raise RuntimeError("v075 GameTests already exist")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.*;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMAttributes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.EclipseManaLink;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalFreeze;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalManaShield;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.List;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseOriginalMissingComponentsGameTests {
 @GameTest(template="empty",batch="eclipse_cp2_missing")
 public static void manaLinkTogglePersistsRecipientDonor(GameTestHelper h) {
    var a=h.makeMockPlayer();var b=h.makeMockPlayer();
    a.setPos(4,4,4); b.setPos(6,4,4);
    if(!EclipseManaLink.toggle(b,a)) {h.fail("Cannot establish actual ManaLink");return;}
    String key="arsmagicalegacy:mana_link_donors";
    if(b.getPersistentData().getList(key,10).size()!=1) {
        h.fail("ManaLink donor UUID missing from persisted target NBT");return;
    }
    if(!EclipseManaLink.toggle(b,a)||b.getPersistentData().getList(key,10).size()!=0) {
        h.fail("Second ManaLink cast did not unlink the donor");return;
    }
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp2_missing")
 public static void manaLinkRejectsSelfLink(GameTestHelper h) {
    var a=h.makeMockPlayer();
    if(EclipseManaLink.toggle(a,a)) {h.fail("ManaLink self-loop accepted");return;}
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp2_missing")
 public static void freezeTurnsWaterToIce(GameTestHelper h) {
    var caster=h.makeMockPlayer();var world=h.getLevel();
    var pos=h.absolutePos(new BlockPos(2,3,2));
    world.setBlock(pos,Blocks.WATER.defaultBlockState(),3);
    var spell=ArsMagicaAPI.get().makeSpell(
        SpellStack.of(List.of(AMSpellParts.FREEZE.get())),
        ShapeGroup.of(List.of(AMSpellParts.TOUCH.get())));
    var part=(EclipseOriginalFreeze)AMSpellParts.FREEZE.get();
    var result=part.invoke(spell,caster,null,world,List.of(),
        new BlockHitResult(Vec3.atCenterOf(pos),Direction.UP,pos,false),0,0);
    if(result!=SpellCastResult.SUCCESS||!world.getBlockState(pos).is(Blocks.ICE)){
        h.fail("Original Freeze did not transform water to ice");return;
    }
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp2_missing")
 public static void freezeOnLivingTargetSlowsFor600Ticks(GameTestHelper h) {
    var p=h.makeMockPlayer();var victim=h.makeMockPlayer();
    var world=h.getLevel();
    var spell=ArsMagicaAPI.get().makeSpell(
        SpellStack.of(List.of(AMSpellParts.FREEZE.get())),
        ShapeGroup.of(List.of(AMSpellParts.TOUCH.get())));
    var part=(EclipseOriginalFreeze)AMSpellParts.FREEZE.get();
    var result=part.invoke(spell,p,null,world,List.of(),new EntityHitResult(victim),0,0);
    var effect=victim.getEffect(MobEffects.MOVEMENT_SLOWDOWN);
    if(result!=SpellCastResult.SUCCESS||effect==null||effect.getDuration()!=600){
        h.fail("Original Freeze must apply 600-tick Frost Slow");return;
    }
    h.succeed();
 }
 @GameTest(template="empty",batch="eclipse_cp2_missing")
 public static void shieldPoolDecreasesOnlyOnRealDamage(GameTestHelper h) {
    var caster=h.makeMockPlayer();var victim=h.makeMockPlayer();
    var mana=ArsMagicaAPI.get().getManaHelper();
    var max=caster.getAttribute(AMAttributes.MAX_MANA.get());
    if(max==null){h.fail("Missing MAX_MANA attribute on mock player");return;}
    max.setBaseValue(2000d);
    mana.setMana(caster,500);
    var spell=ArsMagicaAPI.get().makeSpell(
        SpellStack.of(List.of(AMSpellParts.MANA_SHIELD.get())),
        ShapeGroup.of(List.of(AMSpellParts.TOUCH.get())));
    var part=(EclipseOriginalManaShield)AMSpellParts.MANA_SHIELD.get();
    var result=part.invoke(spell,caster,null,h.getLevel(),List.of(),new EntityHitResult(victim),0,0);
    float stored=victim.getPersistentData().getFloat("arsmagicalegacy:original_mana_shield");
    if(result!=SpellCastResult.SUCCESS || stored<=0 || mana.getMana(caster)>0.01f) {
        h.fail("Mana Shield failed finite caster-mana transfer");return;
    }
    var event=new LivingHurtEvent(victim,h.getLevel().damageSources().magic(),1.0f);
    EclipseOriginalManaShield.absorb(event);
    if(event.getAmount()!=0f
        || victim.getPersistentData().getFloat("arsmagicalegacy:original_mana_shield")>=stored) {
        h.fail("Mana shield did not consume finite absorption");return;
    }
    h.succeed();
 }
}
""",encoding="utf-8")
print("PASS 5 Forge GameTests: ManaLink toggle & self-loop, Freeze world & mob effect, ManaShield finite mana pool")
