#!/usr/bin/env python3
"""CP12 v2.31 – Forge GameTests for server-authoritative original
9-slot Crystal Marker GHOST filter UI. They are defined, not run.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v231_cp12_marker_ghost_menu_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12MarkerGhostMenuGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP12 ghost menu GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP12MarkerGhostMenuGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    private static EclipseCrystalMarkerBlockEntity marker(GameTestHelper h,int type){
        h.setBlock(P,AMBlocks.CRYSTAL_MARKER.get().defaultBlockState()
            .setValue(EclipseCrystalMarkerBlock.TYPE,type));
        return (EclipseCrystalMarkerBlockEntity)h.getBlockEntity(P);
    }
    @GameTest(template="empty",batch="eclipse_cp12_marker_ghost")
    public static void nineOriginalSlotsAndThirtySixPlayerSlots(GameTestHelper h){
        var be=marker(h,3);
        var player=h.makeMockPlayer();
        var menu=new EclipseCrystalMarkerMenu(1,player.getInventory(),be);
        if(menu.slots.size()!=45||be.filters().getSlots()!=9){
            h.fail("Crystal Marker menu must have 9 ghost+36 player slots");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_marker_ghost")
    public static void copiedGhostFilterNeverConsumesPlayerItem(GameTestHelper h){
        var be=marker(h,3);
        var player=h.makeMockPlayer();
        player.getInventory().setItem(0,new ItemStack(Items.DIAMOND,8));
        var menu=new EclipseCrystalMarkerMenu(1,player.getInventory(),be);
        menu.setCarried(new ItemStack(Items.DIAMOND,8));
        menu.clicked(0,0,ClickType.PICKUP,player);
        if(be.getFilterCount(new ItemStack(Items.DIAMOND))!=1
            ||menu.getCarried().getCount()!=8
            ||player.getInventory().getItem(0).getCount()!=8){
            h.fail("Original ghost filter consumed a physical item");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_marker_ghost")
    public static void regulatedGhostCopiesQuantityAndPersists(GameTestHelper h){
        var be=marker(h,4);
        var player=h.makeMockPlayer();
        var menu=new EclipseCrystalMarkerMenu(1,player.getInventory(),be);
        menu.setCarried(new ItemStack(Items.IRON_INGOT,32));
        menu.clicked(0,1,ClickType.PICKUP,player);
        var stored=be.saveWithoutMetadata();
        var restored=new EclipseCrystalMarkerBlockEntity(h.absolutePos(P),
            AMBlocks.CRYSTAL_MARKER.get().defaultBlockState()
                .setValue(EclipseCrystalMarkerBlock.TYPE,4));
        restored.load(stored);
        if(menu.getCarried().getCount()!=32
            ||be.getFilterCount(new ItemStack(Items.IRON_INGOT))!=32
            ||restored.getFilterCount(new ItemStack(Items.IRON_INGOT))!=32){
            h.fail("Original Regulate Export ghost template quantity lost");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_marker_ghost")
    public static void removingGhostTemplateDoesNotCreateItem(GameTestHelper h){
        var be=marker(h,3);
        var player=h.makeMockPlayer();
        var menu=new EclipseCrystalMarkerMenu(1,player.getInventory(),be);
        be.setGhostFilter(0,new ItemStack(Items.EMERALD,4));
        menu.setCarried(ItemStack.EMPTY);
        menu.clicked(0,0,ClickType.PICKUP,player);
        if(!be.filters().getStackInSlot(0).isEmpty()
            ||!menu.getCarried().isEmpty()
            ||player.getInventory().countItem(Items.EMERALD)!=0){
            h.fail("Ghost filter extracted a free item");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.230")!=1:
    raise RuntimeError("CP12 v2.31 follows v2.30")
props.write_text(s.replace("mod_version=1.5.0-restored.230",
                           "mod_version=1.5.0-restored.231"),encoding="utf-8")
print("CP12 v2.31 ghost GUI tests defined (4), CP12 total 32, none run")
