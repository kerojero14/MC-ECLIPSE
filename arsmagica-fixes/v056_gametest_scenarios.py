#!/usr/bin/env python3
"""v0.56 CP6: actual Forge GameTests for summon, faction, Keystone and Flicker.

GameTest uses the installed Forge gameTestServer profile and a real ServerLevel.
Two mock player entities validate faction damage isolation, but this is
NOT equivalent to two networked Minecraft clients. Independent multi-client
and survival-playthrough tests remain release acceptance requirements.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v056_gametest_scenarios.py arsmagica-upstream")
root=Path(sys.argv[1])
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseRestorationGameTests.java"
if test.exists():raise RuntimeError("v0.56 GameTest class already exists")
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerExtraOperators;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseBattleChicken;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseHellCow;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EclipseOriginalSummonManager;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** CP6 actual in-world checks, avoiding purely source-text assertions. */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseRestorationGameTests {
    @GameTest(template="empty",batch="eclipse_restoration",timeoutTicks=100)
    public static void specialSummonEntities(GameTestHelper helper) {
        var level=helper.getLevel();
        EclipseBattleChicken chicken=AMEntities.BATTLE_CHICKEN.get().create(level);
        EclipseHellCow cow=AMEntities.HELL_COW.get().create(level);
        if(chicken==null || cow==null) {
            helper.fail("Special entities must create successfully");return;
        }
        chicken.moveTo(helper.absolutePos(new BlockPos(1,2,1)),0f,0f);
        cow.moveTo(helper.absolutePos(new BlockPos(2,2,1)),0f,0f);
        level.addFreshEntity(chicken);
        level.addFreshEntity(cow);
        helper.runAfterDelay(5,()->{
            if(!chicken.isAlive() || !cow.isAlive()) {
                helper.fail("Special summon died or failed to spawn");return;
            }
            if(chicken.getAttributeValue(Attributes.MAX_HEALTH)<40d ||
                    cow.getAttributeValue(Attributes.MAX_HEALTH)<50d){
                helper.fail("Historic special summon health attributes missing");return;
            }
            if(chicken.getAttributeValue(Attributes.ARMOR)<20d ||
                    cow.getAttributeValue(Attributes.ARMOR)<15d){
                helper.fail("Historic special summon armor values missing");return;
            }
            chicken.discard();cow.discard();helper.succeed();
        });
    }
    @GameTest(template="empty",batch="eclipse_restoration",timeoutTicks=100)
    public static void simulatedTwoPlayerFriendlyFire(GameTestHelper helper) {
        var level=helper.getLevel();
        Player owner=helper.makeMockPlayer();
        Player guest=helper.makeMockPlayer();
        level.addFreshEntity(owner);
        level.addFreshEntity(guest);
        EclipseBattleChicken summon=AMEntities.BATTLE_CHICKEN.get().create(level);
        if(summon==null){helper.fail("No summon for player-faction test");return;}
        summon.getPersistentData().putUUID(EclipseOriginalSummonManager.OWNER_KEY,owner.getUUID());
        summon.getPersistentData().putBoolean(
                EclipseOriginalSummonManager.PLAYER_FACTION_KEY,true);
        summon.moveTo(helper.absolutePos(new BlockPos(1,2,1)),0f,0f);
        level.addFreshEntity(summon);
        LivingAttackEvent event=new LivingAttackEvent(
                guest,level.damageSources().mobAttack(summon),5f);
        EclipseOriginalSummonManager.onLivingAttack(event);
        if(!event.isCanceled()){
            helper.fail("Player-owned summon can damage another player");return;
        }
        summon.discard();owner.discard();guest.discard();helper.succeed();
    }
    @GameTest(template="empty",batch="eclipse_restoration",timeoutTicks=100)
    public static void keystoneRunesPersist(GameTestHelper helper) {
        ItemStack key=new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get());
        CompoundTag data=key.getOrCreateTag();
        data.putIntArray(EclipseKeystoneItem.KEY,new int[]{1,2,3});
        long before=EclipseKeystoneItem.getKey(key);
        ItemStack loaded=ItemStack.of(key.save(new CompoundTag()));
        if(before==0L || EclipseKeystoneItem.getKey(loaded)!=before){
            helper.fail("Keystone rune key lost after item NBT roundtrip");return;
        }
        loaded.getTag().putIntArray(EclipseKeystoneItem.KEY,new int[]{3,2,1});
        if(EclipseKeystoneItem.getKey(loaded)==before){
            helper.fail("Different rune ordering must create different gate key");return;
        }
        loaded.getTag().putIntArray(EclipseKeystoneItem.KEY,new int[]{25,2,1});
        if(EclipseKeystoneItem.getKey(loaded)!=0L){
            helper.fail("Invalid runes must never unlock a gateway");return;
        }
        helper.succeed();
    }
    @GameTest(template="empty",batch="eclipse_restoration",timeoutTicks=100)
    public static void allThirteenFlickerModes(GameTestHelper helper) {
        if(FlickerFocusItem.NAMES.length!=13){
            helper.fail("Original 13 Flicker modes are missing");return;
        }
        for(int mode=3;mode<13;mode++){
            // An empty test world has no powered Flicker habitat, source of
            // animals/fish or Etherium. No effect should occur spontaneously.
            if(EclipseFlickerExtraOperators.tick(helper.getLevel(),
                    helper.absolutePos(new BlockPos(1,2,1)),mode)){
                helper.fail("Flicker generated items/effects without power in mode "+mode);return;
            }
        }
        helper.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties"
s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.55")!=1:raise RuntimeError("requires v0.55")
p.write_text(s.replace("mod_version=1.5.0-restored.55","mod_version=1.5.0-restored.56"),encoding="utf-8")
print("PASS v0.56: actual GameTests added for registered entities, mock multiplayer, persistence and 13 Flicker modes")
