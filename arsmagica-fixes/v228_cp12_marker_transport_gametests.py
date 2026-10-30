#!/usr/bin/env python3
"""CP12 v2.28 - source-side GameTests for original marker item transport.
5 real Forge GameTest methods, source-only. Does not start a server.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v228_cp12_marker_transport_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12MarkerTransportGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP12 marker transport GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerTransport;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.items.ItemStackHandler;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP12MarkerTransportGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    private static EclipseCrystalMarkerBlockEntity marker(GameTestHelper h,int type){
        h.getLevel().setBlock(h.absolutePos(P),
            AMBlocks.CRYSTAL_MARKER.get().defaultBlockState()
              .setValue(EclipseCrystalMarkerBlock.TYPE,type),3);
        return (EclipseCrystalMarkerBlockEntity)h.getLevel().getBlockEntity(h.absolutePos(P));
    }

    @GameTest(template="empty",batch="eclipse_cp12_marker_transport")
    public static void originalInputFilterAndRegulateMultiContract(GameTestHelper h){
        var in=marker(h,0);
        var ore=new ItemStack(Items.IRON_INGOT);
        if(!EclipseCrystalMarkerTransport.acceptInput(in,ore,5)){
            h.fail("Normal Import must allow one item");return;
        }
        // Blank filters are NOT wildcards on Set/Regulate modes.
        h.getLevel().setBlock(h.absolutePos(P),AMBlocks.CRYSTAL_MARKER.get()
            .defaultBlockState().setValue(EclipseCrystalMarkerBlock.TYPE,6),3);
        var filtered=marker(h,6);
        if(filtered.filterHasItem(ore)
            ||EclipseCrystalMarkerTransport.acceptInput(filtered,ore,5)){
            h.fail("Empty Set Import filter must not match everything");return;
        }
        filtered.addFilter(ore);
        if(!EclipseCrystalMarkerTransport.acceptInput(filtered,ore,5)){
            h.fail("Set Import rejects a listed item");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_marker_transport")
    public static void originalOutputModesRespectLikeAndCount(GameTestHelper h){
        var like=marker(h,2);
        var ore=new ItemStack(Items.GOLD_INGOT);
        if(EclipseCrystalMarkerTransport.acceptOutput(like,ore,0)
           ||!EclipseCrystalMarkerTransport.acceptOutput(like,ore,1)){
            h.fail("Like Export must only add already-existing items");return;
        }
        var regulate=marker(h,4);
        if(EclipseCrystalMarkerTransport.acceptOutput(regulate,ore,0)){
            h.fail("Regulate Export with no physical filter must reject");return;
        }
        regulate.addFilter(ore);
        if(!EclipseCrystalMarkerTransport.acceptOutput(regulate,ore,0)
           ||EclipseCrystalMarkerTransport.acceptOutput(regulate,ore,1)){
            h.fail("Regulate Export must stop at physical filter count");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_marker_transport")
    public static void sourceToTargetMovesOneNoDuplication(GameTestHelper h){
        var source=new ItemStackHandler(1);
        var destination=new ItemStackHandler(1);
        source.setStackInSlot(0,new ItemStack(Items.DIAMOND,4));
        boolean ok=EclipseCrystalMarkerTransport.transferOne(
            source,0,destination,0,()->true,h.getLevel(),h.absolutePos(P));
        if(!ok||source.getStackInSlot(0).getCount()!=3
           ||destination.getStackInSlot(0).getCount()!=1){
            h.fail("Marker transfer did not move exactly one item");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_marker_transport")
    public static void unavailableEtheriumRollsBackExtractedStack(GameTestHelper h){
        var source=new ItemStackHandler(1);
        var destination=new ItemStackHandler(1);
        source.setStackInSlot(0,new ItemStack(Items.DIAMOND,4));
        boolean ok=EclipseCrystalMarkerTransport.transferOne(
            source,0,destination,0,()->false,h.getLevel(),h.absolutePos(P));
        if(ok||source.getStackInSlot(0).getCount()!=4
           ||!destination.getStackInSlot(0).isEmpty()){
            h.fail("Marker sent free or missing items when Etherium was empty");return;
        }
        h.succeed();
    }

    @GameTest(template="empty",batch="eclipse_cp12_marker_transport")
    public static void fullDestinationDoesNotExtractSource(GameTestHelper h){
        var source=new ItemStackHandler(1);
        var destination=new ItemStackHandler(1);
        source.setStackInSlot(0,new ItemStack(Items.DIAMOND,4));
        destination.setStackInSlot(0,new ItemStack(Items.COBBLESTONE,64));
        boolean ok=EclipseCrystalMarkerTransport.transferOne(
            source,0,destination,0,()->true,h.getLevel(),h.absolutePos(P));
        if(ok||source.getStackInSlot(0).getCount()!=4
           ||destination.getStackInSlot(0).getCount()!=64){
            h.fail("Full destination destroyed or duplicated item");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.227")!=1:
    raise RuntimeError("v2.28 must follow v2.27")
props.write_text(s.replace("mod_version=1.5.0-restored.227",
                           "mod_version=1.5.0-restored.228"),encoding="utf-8")
print("CP12 v2.28 added 5 marker-Flicker transport Forge GameTests; 25 CP12 defined, zero run.")
