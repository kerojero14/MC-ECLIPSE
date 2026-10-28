#!/usr/bin/env python3
"""CP7 v1.38 – Forge GameTests for real Door/Trapdoor permissions and NBT.

These are real Java Forge GameTest methods added to source; until CI is
manually run they are NOT reported as passed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v138_cp7_door_trapdoor_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP7KeystoneDoorTrapdoorGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP7 GameTests already exist")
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
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP7KeystoneDoorTrapdoorGameTests {
    private static final BlockPos AT=new BlockPos(2,2,2);
    private static ItemStack rune(DyeColor color){
        return new ItemStack(AMItems.COLORED_RUNE.get(color));
    }
    private static void lock(EclipseKeystoneLockBlockEntity be){
        be.runes().setStackInSlot(0,rune(DyeColor.RED));
        be.runes().setStackInSlot(1,rune(DyeColor.BLACK));
        be.runes().setStackInSlot(2,rune(DyeColor.LIME));
    }
    private static ItemStack key(){
        ItemStack item=new ItemStack(AMItems.KEYSTONE_RUNE_KEY.get());
        item.getOrCreateTag().putIntArray(EclipseKeystoneItem.KEY,
            new int[]{DyeColor.RED.getId(),DyeColor.BLACK.getId(),DyeColor.LIME.getId()});
        return item;
    }
    private static EclipseKeystoneLockBlockEntity trap(GameTestHelper h){
        h.setBlock(AT,AMBlocks.KEYSTONE_TRAPDOOR.get());
        return (EclipseKeystoneLockBlockEntity)h.getBlockEntity(AT);
    }

    @GameTest(template="empty",batch="eclipse_cp7_doors")
    public static void trapdoorHasRealThreeRuneBlockEntity(GameTestHelper h){
        var be=trap(h);
        if(be==null || be.runes().getSlots()!=3 ||
           be.runes().getSlotLimit(0)!=1 || be.getLockCode()!=0L){
            h.fail("Trapdoor did not register authentic three-rune lock");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_doors")
    public static void unauthorizedTrapdoorBreakDenied(GameTestHelper h){
        var be=trap(h);
        lock(be);
        var player=h.makeMockPlayer();
        var event=new BlockEvent.BreakEvent(h.getLevel(),be.getBlockPos(),be.getBlockState(),player);
        EclipseKeystoneBreakProtection.onBreak(event);
        if(!event.isCanceled()){
            h.fail("Wrong Keystone should prevent breaking Trapdoor");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_doors")
    public static void matchingKeyInInventoryGrantsDoorRights(GameTestHelper h){
        var be=trap(h);
        lock(be);
        var player=h.makeMockPlayer();
        if(be.canAccess(player)){
            h.fail("Missing key opened locked Trapdoor");return;
        }
        player.getInventory().setItem(18,key());
        if(!be.canAccess(player)){
            h.fail("Valid key in a non-hotbar slot must be accepted");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_doors")
    public static void realDoorBlockHasLowerLockOnly(GameTestHelper h){
        var block=AMBlocks.KEYSTONE_DOOR.get();
        var lower=block.defaultBlockState().setValue(DoorBlock.HALF,DoubleBlockHalf.LOWER);
        var upper=block.defaultBlockState().setValue(DoorBlock.HALF,DoubleBlockHalf.UPPER);
        var createdLower=block.newBlockEntity(h.absolutePos(AT),lower);
        var createdUpper=block.newBlockEntity(h.absolutePos(AT.above()),upper);
        if(!(createdLower instanceof EclipseKeystoneLockBlockEntity) || createdUpper!=null){
            h.fail("Two-block Keystone Door must store lock only in lower half");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_doors")
    public static void lockRejectsCorruptedNbtSlotCount(GameTestHelper h){
        var be=trap(h);
        lock(be);
        CompoundTag nbt=be.saveWithFullMetadata();
        nbt.getCompound("cp7_keystone_lock_runes").putInt("Size",600);
        var loaded=new EclipseKeystoneLockBlockEntity(be.getBlockPos(),be.getBlockState());
        loaded.load(nbt);
        if(loaded.runes().getSlots()!=3 || loaded.getLockCode()!=be.getLockCode()){
            h.fail("Malicious Size changed lock or lost saved key");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_doors")
    public static void runeOrderMattersAndNoKeyMeansNoUse(GameTestHelper h){
        var be=trap(h);
        lock(be);
        var player=h.makeMockPlayer();
        ItemStack wrong=key();
        wrong.getOrCreateTag().putIntArray(EclipseKeystoneItem.KEY,
            new int[]{DyeColor.LIME.getId(),DyeColor.BLACK.getId(),DyeColor.RED.getId()});
        player.getInventory().setItem(10,wrong);
        if(be.canAccess(player)){
            h.fail("Wrong rune order unlocked Keystone Trapdoor");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";v=p.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.137")!=1:raise RuntimeError("v138 follows v137")
p.write_text(v.replace("mod_version=1.5.0-restored.137",
                       "mod_version=1.5.0-restored.138"),encoding="utf-8")
print("CP7 v1.38 six Door/Trapdoor Forge GameTests defined; none executed yet")
