#!/usr/bin/env python3
"""CP8 v1.63 – five Forge GameTests for Seer Stone original Focus consumers.
Tests ARE DEFINED ONLY, not executed; no Actions or JAR build here.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v163_cp8_seer_stone_gametests.py upstream")
root=Path(sys.argv[1])
out=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP8SeerStoneGameTests.java"
if out.exists():raise RuntimeError("CP8 Seer GameTests already exist")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.seer.EclipseSeerStoneBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP8SeerStoneGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    private static EclipseSeerStoneBlockEntity place(GameTestHelper h){
        h.setBlock(P,AMBlocks.SEER_STONE.get());
        return (EclipseSeerStoneBlockEntity)h.getBlockEntity(P);
    }
    @GameTest(template="empty",batch="eclipse_cp8_seer")
    public static void tierFocusRadius(GameTestHelper h){
        var be=place(h);
        if(be.range()!=0){h.fail("Unfocused Seer could detect for free");return;}
        be.inventory().setStackInSlot(0,new ItemStack(AMItems.LESSER_FOCUS.get()));
        if(be.range()!=5){h.fail("Lesser Seer must search five blocks");return;}
        be.inventory().setStackInSlot(0,new ItemStack(AMItems.STANDARD_FOCUS.get()));
        if(be.range()!=10){h.fail("Standard Seer must search ten blocks");return;}
        be.inventory().setStackInSlot(0,new ItemStack(AMItems.GREATER_FOCUS.get()));
        if(be.range()!=15){h.fail("Greater Seer must search fifteen blocks");return;}
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp8_seer")
    public static void runeTripleEncodesExactOrderedKey(GameTestHelper h){
        var be=place(h);
        if(be.runeCode()!=0){h.fail("Empty Seer must not have a key");return;}
        be.inventory().setStackInSlot(2,new ItemStack(AMItems.COLORED_RUNE.get(DyeColor.RED)));
        be.inventory().setStackInSlot(3,new ItemStack(AMItems.COLORED_RUNE.get(DyeColor.BLUE)));
        if(be.runeCode()!=0){h.fail("Partial Seer key must not authorize");return;}
        be.inventory().setStackInSlot(4,new ItemStack(AMItems.COLORED_RUNE.get(DyeColor.GREEN)));
        long code=be.runeCode();
        be.inventory().setStackInSlot(3,new ItemStack(AMItems.COLORED_RUNE.get(DyeColor.YELLOW)));
        if(code<=0 || be.runeCode()==code){
            h.fail("Seer lock must distinguish original ordered rune triples");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp8_seer")
    public static void originalFocusSlotsRejectWrongCategories(GameTestHelper h){
        var be=place(h);
        if(be.inventory().isItemValid(0,new ItemStack(AMItems.PLAYER_FOCUS.get()))
            ||be.inventory().isItemValid(1,new ItemStack(AMItems.LESSER_FOCUS.get()))
            ||be.inventory().isItemValid(1,new ItemStack(AMItems.CHARGE_FOCUS.get()))
            ||!be.inventory().isItemValid(1,new ItemStack(AMItems.ITEM_FOCUS.get()))){
            h.fail("Seer original slots admit inappropriate Foci");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp8_seer")
    public static void focusInventoryAndInversionPersist(GameTestHelper h){
        var be=place(h);
        be.inventory().setStackInSlot(0,new ItemStack(AMItems.STANDARD_FOCUS.get()));
        be.inventory().setStackInSlot(1,new ItemStack(AMItems.MONSTER_FOCUS.get()));
        be.toggleInverted();
        CompoundTag saved=be.saveWithFullMetadata();
        var copy=new EclipseSeerStoneBlockEntity(h.absolutePos(P),
                                                  h.getBlockState(P));
        copy.load(saved);
        if(!copy.inverted()||copy.range()!=10
            ||!copy.inventory().getStackInSlot(1).is(AMItems.MONSTER_FOCUS.get())){
            h.fail("Original Seer Focus inventory or inverse mode lost on NBT roundtrip");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp8_seer")
    public static void withoutLightPowerSeerNeverSignals(GameTestHelper h){
        var be=place(h);
        be.inventory().setStackInSlot(0,new ItemStack(AMItems.GREATER_FOCUS.get()));
        be.inventory().setStackInSlot(1,new ItemStack(AMItems.PLAYER_FOCUS.get()));
        // No LIGHT mana battery anywhere: scanning must NOT create
        // a positive redstone signal regardless of the entity situation.
        h.runAfterDelay(25,()->{
            if(be.hasSight()
                || AMBlocks.SEER_STONE.get().getSignal(h.getBlockState(P),
                    h.getLevel(),h.absolutePos(P),net.minecraft.core.Direction.NORTH)!=0){
                h.fail("Seer emitted free redstone without LIGHT Etherium");return;
            }
            h.succeed();
        });
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.162")!=1:raise RuntimeError("CP8 v1.63 must follow v1.62")
props.write_text(s.replace("mod_version=1.5.0-restored.162",
                           "mod_version=1.5.0-restored.163"),encoding="utf-8")
print("CP8 v1.63 five new Seer Stone original semantics GameTests DEFINED, none executed")
