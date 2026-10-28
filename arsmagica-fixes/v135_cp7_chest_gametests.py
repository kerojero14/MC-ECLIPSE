#!/usr/bin/env python3
"""CP7 v1.35: genuine Forge GameTests for Keystone Chest (not executed).

Original AM2 tests: 27 real item slots, 3 ghost rune slots, exact ordered
three-rune key, matching Keystone anywhere in inventory, server break denial,
NBT persists after reload without allowing corrupted Size to create slots.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v135_cp7_chest_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP7KeystoneChestGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP7 v135 duplicate GameTests")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.*;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP7KeystoneChestGameTests {
    private static final BlockPos POS=new BlockPos(2,2,2);
    private static EclipseKeystoneChestBlockEntity chest(GameTestHelper h){
        h.setBlock(POS,AMBlocks.KEYSTONE_CHEST.get());
        return (EclipseKeystoneChestBlockEntity)h.getBlockEntity(POS);
    }
    private static ItemStack rune(DyeColor color){
        return new ItemStack(AMItems.COLORED_RUNE.get(color));
    }
    private static void install(EclipseKeystoneChestBlockEntity chest){
        chest.getInventory().setStackInSlot(27,rune(DyeColor.RED));
        chest.getInventory().setStackInSlot(28,rune(DyeColor.BLUE));
        chest.getInventory().setStackInSlot(29,rune(DyeColor.GREEN));
    }
    private static ItemStack key(){
        ItemStack key=new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get());
        key.getOrCreateTag().putIntArray(EclipseKeystoneItem.KEY,
            new int[]{DyeColor.RED.getId(),DyeColor.BLUE.getId(),DyeColor.GREEN.getId()});
        return key;
    }
    @GameTest(template="empty",batch="eclipse_cp7_keystone_chest")
    public static void originalThirtySlotsThreeGhostRunes(GameTestHelper h){
        var be=chest(h);
        if(be.getInventory().getSlots()!=30 ||
           be.getInventory().getSlotLimit(27)!=1 ||
           be.getInventory().getSlotLimit(28)!=1 ||
           be.getInventory().getSlotLimit(29)!=1 ||
           !be.getInventory().isItemValid(27,rune(DyeColor.RED)) ||
           be.getInventory().isItemValid(27,new ItemStack(Items.DIAMOND))){
            h.fail("Historical 27+3 slot allocation failed");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_keystone_chest")
    public static void fullRuneCombinationControlsOpen(GameTestHelper h){
        var be=chest(h);
        var player=h.makeMockPlayer();
        if(!be.canAccess(player)){h.fail("Empty rune code should be public");return;}
        install(be);
        if(!be.isLocked() || be.canAccess(player)){
            h.fail("Locked chest exposed to player without matching key");return;
        }
        player.getInventory().setItem(16,key());
        if(!be.canAccess(player)){
            h.fail("Matching Keystone in ordinary inventory must grant access");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_keystone_chest")
    public static void runeOrderCannotBeBypassed(GameTestHelper h){
        var be=chest(h);
        install(be);
        var player=h.makeMockPlayer();
        ItemStack wrong=key();
        wrong.getOrCreateTag().putIntArray(EclipseKeystoneItem.KEY,
            new int[]{DyeColor.BLUE.getId(),DyeColor.RED.getId(),DyeColor.GREEN.getId()});
        player.getInventory().setItem(16,wrong);
        if(be.canAccess(player)){
            h.fail("Different ordered runes granted unauthorized access");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_keystone_chest")
    public static void guiRechecksKeyAfterPlayerLosesIt(GameTestHelper h){
        var be=chest(h);
        var player=h.makeMockPlayer();
        player.moveTo(be.getBlockPos().getX()+.5,be.getBlockPos().getY()+.5,
            be.getBlockPos().getZ()+.5,0,0);
        ItemStack original=key();
        player.getInventory().setItem(8,original);
        install(be);
        var menu=new EclipseKeystoneChestMenu(0,player.getInventory(),be);
        if(!menu.stillValid(player)){h.fail("Real key must authorize active menu");return;}
        player.getInventory().setItem(8,ItemStack.EMPTY);
        if(menu.stillValid(player)){
            h.fail("Removed key must invalidate open Chest GUI");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_keystone_chest")
    public static void lockedChestRejectsForgeBreak(GameTestHelper h){
        var be=chest(h);
        install(be);
        var unauthorized=h.makeMockPlayer();
        var event=new BlockEvent.BreakEvent(h.getLevel(),be.getBlockPos(),be.getBlockState(),
                                            unauthorized);
        EclipseKeystoneBreakProtection.onBreak(event);
        if(!event.isCanceled()){
            h.fail("Forge break event bypassed Keystone lock");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_keystone_chest")
    public static void savedChestItemsAndRunesSurviveRestart(GameTestHelper h){
        var be=chest(h);
        be.getInventory().setStackInSlot(2,new ItemStack(Items.DIAMOND,12));
        install(be);
        CompoundTag save=be.saveWithFullMetadata();
        save.getCompound("cp7_keystone_chest_inventory").putInt("Size",999);
        var loaded=new EclipseKeystoneChestBlockEntity(be.getBlockPos(),be.getBlockState());
        loaded.load(save);
        if(loaded.getInventory().getSlots()!=30 ||
           loaded.getInventory().getStackInSlot(2).getCount()!=12 ||
           loaded.getLockCode()!=be.getLockCode()){
            h.fail("Loaded chest lost real item/rune data or accepted malicious size");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
v=root/"gradle.properties";s=v.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.134")!=1:raise RuntimeError("v135 follows v134")
v.write_text(s.replace("mod_version=1.5.0-restored.134",
                        "mod_version=1.5.0-restored.135"),encoding="utf-8")
print("CP7 v1.35 six real Forge GameTests staged for lock, permissions, inventory, break and persistence (UNEXECUTED)")
