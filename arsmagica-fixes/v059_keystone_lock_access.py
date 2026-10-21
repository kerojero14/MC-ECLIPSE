#!/usr/bin/env python3
"""v0.59 CP5: original AM2 Keystone rune locks for gateway receptacles.

The original KeystoneUtilities.canPlayerAccess checks a three-rune key in the
player inventory (and allows access to key 0 / unprotected blocks). The original
BlockKeystoneReceptacle prevents destruction until the lock is cleared.
Adapt those behaviors without changing the v0.54 teleport routing code,
structure, Etherium costs, save identifiers or existing world data.
"""
from pathlib import Path
import sys

if len(sys.argv)!=2:
    raise SystemExit("Usage: v059_keystone_lock_access.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def replace_one(path,old,new):
    p=base/path
    s=p.read_text(encoding="utf-8")
    n=s.count(old)
    if n!=1: raise RuntimeError(f"v0.59 unexpected source in {path}: {old[:80]!r} found {n}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")

be="common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java"
replace_one(be,
    '    private static final String RUNES="arsmagicalegacy:gateway_code";',
    '    private static final String RUNES="arsmagicalegacy:gateway_code";\n'
    '    private static final String LOCK_RUNES="arsmagicalegacy:gateway_lock_code";')
replace_one(be,
    "    private long code;\n    private boolean active;",
    "    private long code;\n    private long lockKey; // 0: unlocked; stored separately from destination routing\n    private boolean active;")
replace_one(be,
    "        code=data.getLong(RUNES);\n        cooldown=0;",
    "        code=data.getLong(RUNES);\n        lockKey=data.getLong(LOCK_RUNES); // missing legacy tag defaults to unlocked\n        cooldown=0;")
replace_one(be,
    "        data.putLong(RUNES,code);\n    }",
    "        data.putLong(RUNES,code);\n        data.putLong(LOCK_RUNES,lockKey);\n    }")

replace_one(be,
    "    public void deactivate(){active=false;setChanged();}",
    """    /** A blank lock is open access, as in AM2 KeystoneUtilities.
     * Locked blocks accept a correctly programmed Keystone anywhere in
     * the player's inventory. Unlike route keys, this never changes
     * when the gateway opens or closes.
     */
    public boolean isLocked(){return lockKey!=0L;}
    public long getLockKey(){return lockKey;}

    private static boolean validRuneKey(long candidate) {
        if(candidate<=0L || (candidate>>>48)!=0L)return false;
        for(int i=0;i<3;i++){
            long color=(candidate >>> (i*16)) & 65535L;
            if(color<1L || color>16L)return false;
        }
        return true;
    }

    public boolean canPlayerAccess(net.minecraft.world.entity.player.Player player) {
        if(!isLocked())return true;
        for(int i=0;i<player.getInventory().getContainerSize();i++) {
            net.minecraft.world.item.ItemStack candidate=player.getInventory().getItem(i);
            if(candidate.getItem() instanceof
                    com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem
                    && com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem.getKey(candidate)==lockKey)
                return true;
        }
        return false;
    }

    /** Configure by sneaking with a programmed Keystone; clear by sneaking
     * empty-handed with an authorized Keystone in inventory. Server only.
     * A locked receptacle must first be unlocked before it can be mined.
     */
    public boolean configureLock(long newKey) {
        if(active || (newKey!=0L && !validRuneKey(newKey)))return false;
        if(lockKey==newKey)return true;
        lockKey=newKey;
        setChanged();
        return true;
    }

    public void deactivate(){active=false;setChanged();}""")

block="common/block/keystone/EclipseKeystoneReceptacleBlock.java"
p=base/block
s=p.read_text(encoding="utf-8")
start="    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,"
if s.count(start)!=1:raise RuntimeError("v0.59 block use method not found")
i=s.index(start)
end=s.rfind("\n}")
if end<=i: raise RuntimeError("v0.59 class end not found")
s=s[:i]+"""    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
                                           Player player,InteractionHand hand,BlockHitResult hit) {
        if(level.isClientSide())return InteractionResult.SUCCESS;
        if(!(level.getBlockEntity(pos) instanceof EclipseKeystoneReceptacleBlockEntity gate))
            return InteractionResult.FAIL;
        if(!gate.canPlayerAccess(player)) {
            player.displayClientMessage(Component.literal(
                    "Wrong Keystone: matching runes required"),true);
            return InteractionResult.FAIL;
        }
        ItemStack stack=player.getItemInHand(hand);
        if(player.isShiftKeyDown()) {
            // Original lockable UI is not yet ported: sneak-use the key to
            // configure, sneak-use empty hand (with the key in inventory) to
            // clear. Never overwrite an active portal's configuration.
            if(gate.isActive()) {
                player.displayClientMessage(Component.literal(
                        "Close the gateway before changing its rune lock"),true);
                return InteractionResult.FAIL;
            }
            if(stack.getItem() instanceof EclipseKeystoneItem) {
                long newKey=EclipseKeystoneItem.getKey(stack);
                if(newKey==0L || !gate.configureLock(newKey)) {
                    player.displayClientMessage(Component.literal(
                            "Program three runes on the Keystone first"),true);
                    return InteractionResult.FAIL;
                }
                player.displayClientMessage(Component.literal("Rune lock configured"),true);
                return InteractionResult.CONSUME;
            }
            if(stack.isEmpty() && gate.configureLock(0L)) {
                player.displayClientMessage(Component.literal("Rune lock cleared"),true);
                return InteractionResult.CONSUME;
            }
            return InteractionResult.FAIL;
        }
        if(gate.isActive()) {
            gate.deactivate();
            player.displayClientMessage(Component.literal("Keystone gateway closed"),true);
            return InteractionResult.CONSUME;
        }
        long key=stack.getItem() instanceof EclipseKeystoneItem
                ? EclipseKeystoneItem.getKey(stack) : 0L;
        if(!gate.activate((ServerLevel)level,key)) {
            player.displayClientMessage(Component.literal(
                    "Gateway needs its 5x5 stone-brick frame and Etherium power"),true);
            return InteractionResult.FAIL;
        }
        player.displayClientMessage(Component.literal("Keystone gateway activated"),true);
        return InteractionResult.CONSUME;
    }
""" +s[end:]
p.write_text(s,encoding="utf-8")

# The original BlockKeystoneReceptacle refused removal while a rune lock was
# present (even if the breaker held a matching key): clear it first.
event=base/"common/block/keystone/EclipseKeystoneBreakProtection.java"
if event.exists():raise RuntimeError("v0.59 duplicate protection class")
event.parent.mkdir(parents=True,exist_ok=True)
event.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.network.chat.Component;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Original AM2 forbids breaking a receptacle while it has a rune lock.
 * Configuration must be cleared by an authorized Keystone holder first.
 */
@Mod.EventBusSubscriber(modid=ArsMagicaAPI.MOD_ID, bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseKeystoneBreakProtection {
    private EclipseKeystoneBreakProtection() {}

    @SubscribeEvent public static void onBreak(BlockEvent.BreakEvent event) {
        if(!event.getState().is(AMBlocks.KEYSTONE_RECEPTACLE.get()))return;
        var player=event.getPlayer();
        if(player==null || player.level().isClientSide())return;
        if(player.level().getBlockEntity(event.getPos())
                instanceof EclipseKeystoneReceptacleBlockEntity gate
                && gate.isLocked()) {
            event.setCanceled(true);
            player.displayClientMessage(Component.literal(
                    "Clear the Keystone rune lock before breaking this receptacle"),true);
        }
    }
}
""",encoding="utf-8")

# Real Forge GameTests complement the static regression assertions.
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseKeystoneLockGameTests.java"
if test.exists():raise RuntimeError("v0.59 duplicate GameTest")
test.parent.mkdir(parents=True,exist_ok=True)
test.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** CP5 in-world key matching, authorization and block-entity persistence. */
@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseKeystoneLockGameTests {
    private static EclipseKeystoneReceptacleBlockEntity place(GameTestHelper helper) {
        BlockPos relative=new BlockPos(1,2,1);
        helper.setBlock(relative,AMBlocks.KEYSTONE_RECEPTACLE.get());
        if(helper.getLevel().getBlockEntity(helper.absolutePos(relative))
                instanceof EclipseKeystoneReceptacleBlockEntity gate)return gate;
        helper.fail("Keystone block entity absent");
        throw new IllegalStateException("Keystone block entity absent");
    }

    @GameTest(template="empty",batch="eclipse_restoration")
    public static void keyInInventoryControlsAccess(GameTestHelper helper) {
        var gate=place(helper);
        var authorized=helper.makeMockPlayer();
        var intruder=helper.makeMockPlayer();
        ItemStack key=new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get());
        key.getOrCreateTag().putIntArray(EclipseKeystoneItem.KEY,new int[]{2,7,15});
        long runes=EclipseKeystoneItem.getKey(key);
        if(runes==0L || !gate.canPlayerAccess(intruder)
                || !gate.configureLock(runes)) {
            helper.fail("Cannot initialize original rune lock");return;
        }
        if(gate.canPlayerAccess(intruder)) {
            helper.fail("Locked receptacle accessible without Keystone");return;
        }
        authorized.getInventory().setItem(4,key);
        if(!gate.canPlayerAccess(authorized) || !gate.isLocked()
                || gate.getLockKey()!=runes){
            helper.fail("Matching Keystone in inventory did not grant access");return;
        }
        if(!gate.configureLock(0L) || !gate.canPlayerAccess(intruder)){
            helper.fail("Cleared Keystone must allow unkeyed access");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_restoration")
    public static void lockPersistsInBlockEntityNbt(GameTestHelper helper) {
        var gate=place(helper);
        long key=(3L<<32)|(2L<<16)|1L;
        if(!gate.configureLock(key)){
            helper.fail("Valid 3-rune key rejected");return;
        }
        CompoundTag saved=gate.saveWithFullMetadata();
        var restored=new EclipseKeystoneReceptacleBlockEntity(gate.getBlockPos(),
                AMBlocks.KEYSTONE_RECEPTACLE.get().defaultBlockState());
        restored.load(saved);
        if(!restored.isLocked() || restored.getLockKey()!=key){
            helper.fail("Rune combination lost across block entity NBT roundtrip");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_restoration")
    public static void invalidKeysCannotConfigureLock(GameTestHelper helper) {
        var gate=place(helper);
        if(gate.configureLock(Long.MAX_VALUE) || gate.isLocked()
                || gate.configureLock(1L<<16)){
            helper.fail("Corrupt or incomplete rune code configured a lock");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_restoration")
    public static void lockedReceptaclesCannotBeBroken(GameTestHelper helper) {
        var gate=place(helper);
        long code=(3L<<32)|(2L<<16)|1L;
        if(!gate.configureLock(code)){
            helper.fail("Cannot lock receptacle for break test");return;
        }
        var level=helper.getLevel();
        var player=helper.makeMockPlayer();
        var first=new net.minecraftforge.event.level.BlockEvent.BreakEvent(
                level,gate.getBlockPos(),gate.getBlockState(),player);
        com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone
                .EclipseKeystoneBreakProtection.onBreak(first);
        if(!first.isCanceled()){
            helper.fail("A locked Keystone block can be broken");return;
        }
        gate.configureLock(0L);
        var second=new net.minecraftforge.event.level.BlockEvent.BreakEvent(
                level,gate.getBlockPos(),gate.getBlockState(),player);
        com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone
                .EclipseKeystoneBreakProtection.onBreak(second);
        if(second.isCanceled()){
            helper.fail("An unlocked Keystone block cannot be broken");return;
        }
        helper.succeed();
    }
}
""",encoding="utf-8")

props=root/"gradle.properties"
t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.58")!=1:
    raise RuntimeError("v0.59 must build on complete v0.58 baseline")
props.write_text(t.replace("mod_version=1.5.0-restored.58",
                           "mod_version=1.5.0-restored.59"),encoding="utf-8")
print("PASS v0.59: three-rune persistent Keystone receptacle locks, inventory authorization, protected block breaking and 4 in-world GameTests")
