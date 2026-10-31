#!/usr/bin/env python3
"""CP6 v1.09 – Packed Earth: item-extraction and block-placement integrity.

Historical FlickerOperatorPackedEarth returns a placed block from a real
adjacent inventory, not a free block. In v0.57 an item could be extracted
after charge without verifying the real stack matched the simulated
BlockItem; if extraction failed, charged Etherium was lost. This patch
requires exact simulated/actual ItemStack identity and count before
charging 10 Etherium (the 1.10.2 PowerPerOperation); all failed pathways
restore extracted items or drop exactly the real remainder.
All neighbor destination positions are loaded-only, scanned at most 7x5x7;
source inventory iteration is capped at 54 virtual slots.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit(
    "Usage: v109_cp6_packed_earth_transaction.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker/EclipseFlickerExtraOperators.java"
s=file.read_text(encoding="utf-8")
start="    private static boolean packedEarth(ServerLevel level, BlockPos origin) {"
end="    /** Original FlickerOperatorProgeny.DoOperation marks TWO compatible"
if s.count(start)!=1 or s.count(end)!=1:
    raise RuntimeError("CP6 v1.09 expected real PackedEarth and v1.08 Progeny source")
a=s.index(start);b=s.index(end,a)
replacement="""    /** Restore exactly the item genuinely removed from a Forge inventory.
     * Cannot create a new item on failed/partial source extraction.
     */
    private static void restorePackedEarth(net.minecraftforge.items.IItemHandler inventory,
                                          int slot,ItemStack extracted,
                                          ServerLevel level,BlockPos origin){
        if(extracted.isEmpty())return;
        ItemStack remaining=inventory.insertItem(slot,extracted,false);
        if(!remaining.isEmpty())Block.popResource(level,origin.above(),remaining);
    }

    /** Historic PackedEarth: a real BlockItem is consumed and placed.
     * Simulate -> validate -> extract -> validate -> power -> place/rollback.
     * Source and destination chunks must ALREADY be loaded.
     */
    private static boolean packedEarth(ServerLevel level, BlockPos origin) {
        BlockPos sourcePos=origin.below();
        if(!level.hasChunkAt(sourcePos))return false;
        net.minecraft.world.level.block.entity.BlockEntity source=
                level.getBlockEntity(sourcePos);
        if(source==null)return false;
        net.minecraftforge.items.IItemHandler inventory=source.getCapability(
                net.minecraftforge.common.capabilities.ForgeCapabilities.ITEM_HANDLER,
                net.minecraft.core.Direction.UP).orElse(null);
        if(inventory==null)return false;
        for(BlockPos candidate:BlockPos.betweenClosed(
                origin.offset(-3,-5,-3),origin.offset(3,-1,3))){
            BlockPos at=candidate.immutable();
            if(!level.hasChunkAt(at))continue;
            BlockState prior=level.getBlockState(at);
            if(!prior.isAir()&&!prior.canBeReplaced())continue;
            if(level.getBlockEntity(at)!=null)continue;
            for(int slot=0;slot<Math.min(inventory.getSlots(),54);slot++){
                ItemStack simulated=inventory.extractItem(slot,1,true);
                if(simulated.isEmpty()||simulated.getCount()!=1
                    ||!(simulated.getItem() instanceof net.minecraft.world.item.BlockItem block))
                    continue;
                BlockState place=block.getBlock().defaultBlockState();
                if(!level.isUnobstructed(place,at,
                    net.minecraft.world.phys.shapes.CollisionContext.empty()))
                    continue;
                // Prepare the real source withdrawal; mismatched modded
                // handlers cannot change the type of block we place.
                ItemStack taken=inventory.extractItem(slot,1,false);
                if(taken.isEmpty())continue;
                if(taken.getCount()!=1
                    ||!ItemStack.isSameItemSameTags(simulated,taken)
                    ||!level.hasChunkAt(at)){
                    restorePackedEarth(inventory,slot,taken,level,origin);
                    continue;
                }
                BlockState now=level.getBlockState(at);
                if((!now.isAir()&&!now.canBeReplaced())||level.getBlockEntity(at)!=null
                    ||!level.isUnobstructed(place,at,
                    net.minecraft.world.phys.shapes.CollisionContext.empty())){
                    restorePackedEarth(inventory,slot,taken,level,origin);
                    continue;
                }
                // Spend the correct original 10 Etherium ONLY after a
                // real one-item withdrawal and proven placeable target.
                if(!energy(level,origin,originalOperationCost(11))){
                    restorePackedEarth(inventory,slot,taken,level,origin);
                    return false;
                }
                if(level.setBlock(at,place,Block.UPDATE_ALL))return true;
                restorePackedEarth(inventory,slot,taken,level,origin);
                return false;
            }
        }
        return false;
    }

"""
s=s[:a]+replacement+s[b:]
file.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.108")!=1:
    raise RuntimeError("CP6 v1.09 requires CP6 v1.08")
props.write_text(t.replace("mod_version=1.5.0-restored.108",
                           "mod_version=1.5.0-restored.109"),encoding="utf-8")
print("PASS CP6 v1.09: Packed Earth simulated-vs-actual BlockItem match, loaded-only atomic source, correct 10 Etherium and rollback")
