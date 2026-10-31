#!/usr/bin/env python3
"""CP12 v2.29: original ItemTransport Arcane-affinity batch allowance.
The user's original FlickerOperatorItemTransport.DoOperation accumulates
+32 items per nearby ARCANE upgrade (minimum one item). Etherium energy
is charged once per successful operation, never once per individual item.
Regulate filters cap transfer to the actual permitted number of items.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v229_cp12_marker_arcane_batch.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/crystal/EclipseCrystalMarkerTransport.java"
s=p.read_text(encoding="utf-8")
def patch(a,b):
 global s
 if s.count(a)!=1:raise RuntimeError("CP12 v2.29 transport anchor drift "+a[:85]+" count="+str(s.count(a)))
 s=s.replace(a,b,1)
patch("""    private EclipseCrystalMarkerTransport(){}

    /** Original marker list""",
"""    private EclipseCrystalMarkerTransport(){}

    /** The original operator adds 32 items per nearby Arcane affinity
     * upgrade. With no Arcane jar its baseline is one item. This is an
     * amount-per-operation modifier, not a speed or Etherium multiplier.
     */
    public static int arcaneBatch(java.util.Collection<String> affinities){
        int arcane=0;
        for(String affinity:affinities)
            if("arcane".equals(affinity))arcane++;
        return Math.max(1,Math.min(192,arcane*32));
    }

    /** Original marker list""")
patch("""        // In old AM2 a controller walks its input list fairly. The port
        // uses deterministic order with a persisted rotating cursor per
        // Habitat; avoids permanently starving later input markers.
        long now=server.getGameTime();""",
"""        // Original adjacent Arcane Flickers increase item quantity, not
        // operation frequency; all such items incur ONE operation fee.
        int batchLimit=arcaneBatch(controller.getNeighborUpgradeAffinities());
        // Rotate among inputs using server time so no single early input
        // permanently starves other markers.
        long now=server.getGameTime();""")
patch("""                    for(int dest=0;dest<Math.min(MAX_SLOTS_PER_INVENTORY,
                                                 target.inventory.getSlots());dest++){
                        if(!target.inventory.insertItem(dest,proposal,true).isEmpty())continue;
                        int originSlot=slot;
                        int targetSlot=dest;
                        boolean moved=transferOne(source.inventory,originSlot,
                            target.inventory,targetSlot,
                            ()-> {
                                int fee=EclipseFlickerExtraOperators.originalOperationCost(0);
                                return fee>0 && EtheriumNetwork.take(server,habitat,fee)==fee;
                            },server,input.getBlockPos());
                        if(moved){""",
"""                    // The original Regulate operators keep one or more
                    // filtered items in a source / cap destination quantity.
                    // The batch must not jump past either physical threshold.
                    int allowed=Math.min(batchLimit,
                        Math.max(0,countItems(source.inventory,proposal)));
                    if(input.type()==5)
                        allowed=Math.min(allowed,Math.max(0,
                            countItems(source.inventory,proposal)-input.getFilterCount(proposal)));
                    if(output.type()==4||output.type()==5||output.type()==8)
                        allowed=Math.min(allowed,Math.max(0,
                            output.getFilterCount(proposal)-already));
                    if(allowed<=0)continue;
                    for(int dest=0;dest<Math.min(MAX_SLOTS_PER_INVENTORY,
                                                 target.inventory.getSlots());dest++){
                        if(!target.inventory.insertItem(dest,proposal,true).isEmpty())continue;
                        int originSlot=slot;
                        int targetSlot=dest;
                        int moved=transferBatch(source.inventory,originSlot,
                            target.inventory,targetSlot,allowed,
                            ()-> {
                                int fee=EclipseFlickerExtraOperators.originalOperationCost(0);
                                return fee>0 && EtheriumNetwork.take(server,habitat,fee)==fee;
                            },server,input.getBlockPos());
                        if(moved>0){""")
start="    public static boolean transferOne(IItemHandler source,int srcSlot,"
end="    private static void restore(IItemHandler handler,int slot,ItemStack stack,"
i=s.find(start)
j=s.find(end)
if i<0 or j<=i or s.count(start)!=1 or s.count(end)!=1:raise RuntimeError("CP12 transferOnce method anchor moved")
replacement=r"""    public static boolean transferOne(IItemHandler source,int srcSlot,
                                      IItemHandler target,int dstSlot,
                                      BooleanSupplier energy,
                                      Level level,BlockPos origin){
        return transferBatch(source,srcSlot,target,dstSlot,1,energy,level,origin)==1;
    }

    /** The single authorized paid batch may contain 1–192 items, but
     * only from one real source slot and into one real destination slot.
     * Simulate every inventory operation first; charge once after real
     * extraction and rollback on denied power or destination mismatch.
     */
    public static int transferBatch(IItemHandler source,int srcSlot,
                                    IItemHandler target,int dstSlot,int amount,
                                    BooleanSupplier energy,
                                    Level level,BlockPos origin){
        if(source==target||srcSlot<0||dstSlot<0||amount<=0
           ||srcSlot>=source.getSlots()||dstSlot>=target.getSlots())return 0;
        ItemStack simulated=source.extractItem(srcSlot,Math.min(amount,192),true);
        if(simulated.isEmpty()||simulated.getCount()<=0)return 0;
        ItemStack refusedPreview=target.insertItem(dstSlot,simulated.copy(),true);
        int quantity=simulated.getCount()-
            (refusedPreview.isEmpty()?0:refusedPreview.getCount());
        if(quantity<=0)return 0;
        ItemStack taken=source.extractItem(srcSlot,quantity,false);
        if(taken.isEmpty())return 0;
        if(taken.getCount()!=quantity
            ||!ItemStack.isSameItemSameTags(simulated,taken)
            ||!target.insertItem(dstSlot,taken,true).isEmpty()){
            restore(source,srcSlot,taken,level,origin);
            return 0;
        }
        if(!energy.getAsBoolean()){
            restore(source,srcSlot,taken,level,origin);
            return 0;
        }
        ItemStack remainder=target.insertItem(dstSlot,taken,false);
        int accepted=taken.getCount()-(remainder.isEmpty()?0:remainder.getCount());
        if(!remainder.isEmpty())restore(source,srcSlot,remainder,level,origin);
        return Math.max(0,accepted);
    }
"""
s=s[:i]+replacement+s[j:]
p.write_text(s,encoding="utf-8")

# Three additional batch-level GameTests, not fake unit tests.
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12MarkerBatchGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP12 batch GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerTransport;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.items.ItemStackHandler;
import java.util.List;
import java.util.concurrent.atomic.AtomicInteger;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP12MarkerBatchGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    @GameTest(template="empty",batch="eclipse_cp12_marker_batch")
    public static void arcaneUpgradeCountMatchesOriginalMultipliedAmount(GameTestHelper h){
        if(EclipseCrystalMarkerTransport.arcaneBatch(List.of())!=1
           ||EclipseCrystalMarkerTransport.arcaneBatch(List.of("arcane"))!=32
           ||EclipseCrystalMarkerTransport.arcaneBatch(List.of("arcane","arcane"))!=64
           ||EclipseCrystalMarkerTransport.arcaneBatch(List.of("air","arcane"))!=32){
            h.fail("Original ARCANE x32 transport amount regression");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_marker_batch")
    public static void thirtyTwoItemBatchChargedExactlyOnce(GameTestHelper h){
        var source=new ItemStackHandler(1);
        var target=new ItemStackHandler(1);
        source.setStackInSlot(0,new ItemStack(Items.IRON_INGOT,45));
        AtomicInteger bill=new AtomicInteger();
        int moved=EclipseCrystalMarkerTransport.transferBatch(source,0,target,0,32,
            ()->{bill.incrementAndGet();return true;},h.getLevel(),h.absolutePos(P));
        if(moved!=32||bill.get()!=1
            ||source.getStackInSlot(0).getCount()!=13
            ||target.getStackInSlot(0).getCount()!=32){
            h.fail("Arcane batch duplicated items or charged per item");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_marker_batch")
    public static void deniedPowerRestoresFullArcaneBatch(GameTestHelper h){
        var source=new ItemStackHandler(1);
        var target=new ItemStackHandler(1);
        source.setStackInSlot(0,new ItemStack(Items.IRON_INGOT,45));
        int moved=EclipseCrystalMarkerTransport.transferBatch(source,0,target,0,32,
            ()->false,h.getLevel(),h.absolutePos(P));
        if(moved!=0||source.getStackInSlot(0).getCount()!=45
            ||!target.getStackInSlot(0).isEmpty()){
            h.fail("Power denied: failed atomic batch rollback");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.228")!=1:
    raise RuntimeError("v2.29 must follow v2.28")
props.write_text(v.replace("mod_version=1.5.0-restored.228",
                           "mod_version=1.5.0-restored.229"),encoding="utf-8")
print("CP12 v2.29 implemented original Arcane x32 item-batch with one Etherium fee; 28 CP12 GameTests defined, zero executed.")
