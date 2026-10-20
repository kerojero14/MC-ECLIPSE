#!/usr/bin/env python3
"""v0.56: real Forge GameTests of survival recipe items, multiplayer access and summons.

The 1.20.1 Forge Gradle project already configures runGameTestServer with
sourceSets.test and Forge @GameTestHolder(arsmagicalegacy). Reuse the existing
empty.nbt GameTest structure. These are server-side world tests, not claims
of human-client multiplayer end-to-end coverage.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v056_runtime_game_tests.py arsmagica-upstream")
root=Path(sys.argv[1])
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/RestoredMechanicsGameTests.java"
if test.exists():raise RuntimeError("Restored acceptance suite already exists")
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.EclipseOriginalSummonManager;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import java.util.Arrays;

/** Tests execute in a real dedicated Forge GameTest server/world. */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class RestoredMechanicsGameTests {
    private static final String BATCH="restored_mechanics";

    @GameTest(template="empty", batch=BATCH,timeoutTicks=100)
    public static void survivalKeystoneThreeRunes(GameTestHelper test) {
        ServerLevel server=test.getLevel();
        Player player=test.makeMockPlayer();
        ItemStack key=new ItemStack(AMItems.KEYSTONE.get());
        player.setItemInHand(InteractionHand.MAIN_HAND,key);
        player.setItemInHand(InteractionHand.OFF_HAND,
                new ItemStack(ColoredRuneItem.byColor(DyeColor.RED),3));
        for(int i=0;i<3;i++) AMItems.KEYSTONE.get().use(server,player,InteractionHand.MAIN_HAND);
        if(EclipseKeystoneItem.getRunes(key).length!=3 || EclipseKeystoneItem.getKey(key)==0)
            test.fail("Survival Keystone did not insert exactly three runes");
        if(player.getOffhandItem().getCount()!=0)
            test.fail("Survival Keystone produced free colored runes");
        AMItems.KEYSTONE.get().use(server,player,InteractionHand.MAIN_HAND); // full; no extra consumed
        if(EclipseKeystoneItem.getRunes(key).length!=3)
            test.fail("Full Keystone accepted a fourth rune");
        player.setShiftKeyDown(true);
        AMItems.KEYSTONE.get().use(server,player,InteractionHand.MAIN_HAND);
        if(EclipseKeystoneItem.getKey(key)!=0)
            test.fail("Keystone reset retained a valid portal key");
        test.succeed();
    }

    @GameTest(template="empty", batch=BATCH,timeoutTicks=80)
    public static void multiplayerDifferentKeysRejectCrossAccess(GameTestHelper test) {
        ItemStack alpha=new ItemStack(AMItems.KEYSTONE.get());
        ItemStack beta=new ItemStack(AMItems.KEYSTONE.get());
        alpha.getOrCreateTag().putIntArray(EclipseKeystoneItem.RUNES,new int[]{1,2,3});
        beta.getOrCreateTag().putIntArray(EclipseKeystoneItem.RUNES,new int[]{1,3,2});
        long a=EclipseKeystoneItem.getKey(alpha),b=EclipseKeystoneItem.getKey(beta);
        if(a==0 || b==0 || a==b) test.fail("Keystone key combinations collide");
        BlockPos pos=test.absolutePos(new BlockPos(2,5,2));
        var gate=new EclipseKeystoneReceptacleBlockEntity(pos,AMBlocks.KEYSTONE_RECEPTACLE.get().defaultBlockState());
        if(!gate.canAccept(a))test.fail("Unused gate rejects valid first key");
        gate.configure(a);
        if(gate.canAccept(b))test.fail("Second player's wrong key unlocked another owner's gate");
        test.succeed();
    }

    @GameTest(template="empty", batch=BATCH,timeoutTicks=80)
    public static void keystoneFrameAndWorldNbtPersistence(GameTestHelper test) {
        ServerLevel level=test.getLevel();
        BlockPos anchor=test.absolutePos(new BlockPos(2,5,2));
        level.setBlock(anchor,AMBlocks.KEYSTONE_RECEPTACLE.get().defaultBlockState(),3);
        for(int y=1;y<=3;y++) {
            level.setBlock(anchor.below(y),Blocks.AIR.defaultBlockState(),3);
            level.setBlock(anchor.offset(-2,-y,0),Blocks.STONE_BRICKS.defaultBlockState(),3);
            level.setBlock(anchor.offset( 2,-y,0),Blocks.STONE_BRICKS.defaultBlockState(),3);
        }
        for(int x=-2;x<=2;x++)
            level.setBlock(anchor.offset(x,-4,0),Blocks.STONE_BRICKS.defaultBlockState(),3);
        if(!(level.getBlockEntity(anchor) instanceof EclipseKeystoneReceptacleBlockEntity gate))
            test.fail("Keystone Receptacle BlockEntity was not attached in server world");
        else {
            if(!gate.frameReady())test.fail("Valid 5x4 stone-brick arch rejected");
            gate.pair(123456L,anchor.offset(6,0,0));
            CompoundTag nbt=gate.saveWithFullMetadata();
            var reloaded=new EclipseKeystoneReceptacleBlockEntity(anchor,
                    AMBlocks.KEYSTONE_RECEPTACLE.get().defaultBlockState());
            reloaded.load(nbt);
            if(!reloaded.canAccept(123456L) || reloaded.canAccept(654321L))
                test.fail("Keystone key was lost or corrupted by save/reload");
            level.setBlock(anchor.offset(2,-2,0),Blocks.AIR.defaultBlockState(),3);
            if(gate.frameReady())test.fail("Broken stone-brick arch still allows portals");
        }
        test.succeed();
    }

    @GameTest(template="empty",batch=BATCH,timeoutTicks=80)
    public static void registeredSpecialMobsHaveOriginalCombatStats(GameTestHelper test) {
        var chicken=AMEntities.BATTLE_CHICKEN.get().create(test.getLevel());
        var cow=AMEntities.HELL_COW.get().create(test.getLevel());
        if(chicken==null || cow==null)test.fail("Special summon entity registration failed");
        else {
            if(chicken.getMaxHealth()<40f || cow.getMaxHealth()<50f)
                test.fail("Special summon health attributes were not loaded");
            if(chicken.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE)<6d ||
                    cow.getAttributeValue(net.minecraft.world.entity.ai.attributes.Attributes.ATTACK_DAMAGE)<10d)
                test.fail("Special summon melee strength not registered");
        }
        test.succeed();
    }

    @GameTest(template="empty",batch=BATCH,timeoutTicks=80)
    public static void summonLimitAcrossLoadedWorld(GameTestHelper test) {
        ServerLevel server=test.getLevel();
        Player caster=test.makeMockPlayer();
        BlockPos base=test.absolutePos(new BlockPos(2,5,2));
        caster.moveTo(Vec3.atBottomCenterOf(base));
        for(int i=0;i<3;i++) {
            Vec3 at=Vec3.atBottomCenterOf(base.offset(i*2,0,0));
            if(!EclipseOriginalSummonManager.summon(server,caster,EntityType.ZOMBIE,at,400))
                test.fail("Legitimate player summon "+i+" was rejected");
        }
        if(EclipseOriginalSummonManager.summon(server,caster,EntityType.ZOMBIE,
                Vec3.atBottomCenterOf(base.offset(8,0,0)),400))
            test.fail("Summon limit accepted a fourth creature from same player");
        test.succeed();
    }

    @GameTest(template="empty",batch=BATCH,timeoutTicks=80)
    public static void allThirteenFlickerModesPersist(GameTestHelper test) {
        if(FlickerFocusItem.NAMES.length!=13)
            test.fail("Original 13 Flicker modes missing from registry");
        ItemStack focus=new ItemStack(AMItems.FLICKER_FOCUS.get());
        for(int i=0;i<13;i++) {
            focus.getOrCreateTag().putInt(FlickerFocusItem.MODE,i);
            if(FlickerFocusItem.getMode(focus)!=i)
                test.fail("Flicker mode "+i+" did not round-trip through NBT");
        }
        test.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.55")!=1:raise RuntimeError("Requires v0.55")
props.write_text(s.replace("mod_version=1.5.0-restored.55","mod_version=1.5.0-restored.56"),encoding="utf-8")
print("PASS v0.56: six dedicated server Forge GameTests for survival, cross-key access, save/reload, summons and Flicker")
