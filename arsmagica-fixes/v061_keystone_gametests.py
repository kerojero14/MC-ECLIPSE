#!/usr/bin/env python3
"""v0.61: Forge GameTests for physical Keystone rune stacks, Rune Bag and locks."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v061_keystone_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseKeystoneInventoryGameTests.java"
if p.exists():raise RuntimeError("v0.61 duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.runebag.RuneBagContainer;
import com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneLockMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder(ArsMagicaAPI.MOD_ID)
public final class EclipseKeystoneInventoryGameTests {
    @GameTest(template="empty",batch="eclipse_restoration")
    public static void realSlotsConsumeNoRunesAndReturnOnClose(GameTestHelper helper) {
        var player=helper.makeMockPlayer();
        player.getInventory().selected=0;
        ItemStack key=new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get());
        player.getInventory().setItem(0,key);
        var red=ColoredRuneItem.byColor(DyeColor.RED);
        var blue=ColoredRuneItem.byColor(DyeColor.BLUE);
        player.getInventory().setItem(1,new ItemStack(red,2));
        player.getInventory().setItem(2,new ItemStack(blue,1));
        var menu=new EclipseKeystoneMenu(1,player.getInventory(),InteractionHand.MAIN_HAND);
        menu.slots.get(0).set(player.getInventory().removeItem(1,1));
        menu.slots.get(1).set(player.getInventory().removeItem(1,1));
        menu.slots.get(2).set(player.getInventory().removeItem(2,1));
        if(!menu.program() || !menu.save("Home")) {
            helper.fail("Real rune slots could not program or save the Keystone");return;
        }
        if(!java.util.Arrays.equals(EclipseKeystoneItem.getColors(key),
                new int[]{DyeColor.RED.getId(),DyeColor.RED.getId(),DyeColor.BLUE.getId()})) {
            helper.fail("Rune position order changed");return;
        }
        menu.removed(player);
        int reds=0,blues=0;
        for(int i=0;i<player.getInventory().getContainerSize();i++){
            ItemStack stack=player.getInventory().getItem(i);
            if(stack.getItem()==red)reds+=stack.getCount();
            if(stack.getItem()==blue)blues+=stack.getCount();
        }
        if(reds!=2 || blues!=1){
            helper.fail("Rune stacks were duplicated or lost on menu close");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_restoration")
    public static void runeBagIsTheActualStorageAndPersists(GameTestHelper helper) {
        var player=helper.makeMockPlayer();
        player.getInventory().selected=0;
        player.getInventory().setItem(0,new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get()));
        ItemStack bag=new ItemStack(AMItems.RUNE_BAG.get());
        player.getInventory().setItem(3,bag);
        var red=ColoredRuneItem.byColor(DyeColor.RED);
        new RuneBagContainer(bag).setItem(DyeColor.RED.getId(),new ItemStack(red,3));
        var menu=new EclipseKeystoneMenu(2,player.getInventory(),InteractionHand.MAIN_HAND);
        if(!menu.hasRuneBag() ||
                menu.slots.get(3+DyeColor.RED.getId()).getItem().getCount()!=3){
            helper.fail("Real Rune Bag NBT was not available in Keystone editor");return;
        }
        var slot=menu.slots.get(3+DyeColor.RED.getId());
        ItemStack one=slot.remove(1);
        menu.slots.get(0).set(one);
        if(!new RuneBagContainer(bag).getItem(DyeColor.RED.getId()).is(red)
                || new RuneBagContainer(bag).getItem(DyeColor.RED.getId()).getCount()!=2){
            helper.fail("Rune Bag changes not saved to actual Rune Bag NBT");return;
        }
        menu.removed(player);
        int total=0;
        for(int i=0;i<player.getInventory().getContainerSize();i++){
            ItemStack it=player.getInventory().getItem(i);
            if(it.getItem()==red)total+=it.getCount();
        }
        total+=new RuneBagContainer(bag).getItem(DyeColor.RED.getId()).getCount();
        if(total!=3){
            helper.fail("Rune Bag transfer lost or duplicated items");return;
        }
        helper.succeed();
    }

    @GameTest(template="empty",batch="eclipse_restoration")
    public static void lockMenuRespectsInventoryKeys(GameTestHelper helper){
        var player=helper.makeMockPlayer();
        BlockPos relative=new BlockPos(1,2,1);
        helper.setBlock(relative,AMBlocks.KEYSTONE_RECEPTACLE.get());
        BlockPos position=helper.absolutePos(relative);
        if(!(helper.getLevel().getBlockEntity(position)
                instanceof EclipseKeystoneReceptacleBlockEntity gate)){
            helper.fail("No Keystone lock receptacle");return;
        }
        var menu=new EclipseKeystoneLockMenu(3,player.getInventory(),position);
        if(!menu.stillValid(player)){
            helper.fail("Unprotected lockable menu not accessible");return;
        }
        long key=(3L<<32)|(2L<<16)|1L;
        if(!gate.configureLock(key)||menu.stillValid(player)){
            helper.fail("Locked menu accessible without matching Keystone");return;
        }
        ItemStack keystone=new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get());
        keystone.getOrCreateTag().putIntArray(EclipseKeystoneItem.KEY,new int[]{0,1,2});
        player.getInventory().setItem(1,keystone);
        if(!menu.stillValid(player)){
            helper.fail("Matching Keystone failed lockable menu authorization");return;
        }
        helper.succeed();
    }
}
""",encoding="utf-8")
print("PASS v0.61: physical runes, Rune Bag storage and lockable access GameTests")
