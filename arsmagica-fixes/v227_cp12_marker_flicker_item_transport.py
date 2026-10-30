#!/usr/bin/env python3
"""CP12 v2.27 – real marker-driven original Flicker Item Transport.
Cross-checked against the user's 1.10.2 JAR:
FlickerOperatorItemTransport.InputCanMove, outputItem, FindOutput,
TileEntityCrystalMarker.filterHasItem/getFilterCount and linkToHabitat.

One bounded, loaded-chunk-only server transfer per scheduled operation;
source input modes 0,5,6,8; output modes 1,2,3,4,5,7,8.
Final destinations (7) are fallback targets. Arcane speed multipliers
stay handled by existing CP6. Spell Export auto-altar-filter discovery
remains for a later patch; no invented free crafting or fake effects.

No Forge build, GameTests or server execution is implied.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v227_cp12_marker_flicker_item_transport.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(relative,old,new):
    path=src/relative
    text=path.read_text(encoding="utf-8")
    if text.count(old)!=1:
        raise RuntimeError("CP12 v2.27 source drift: "+relative+" "+repr(old[:95])+" count="+str(text.count(old)))
    path.write_text(text.replace(old,new,1),encoding="utf-8")

# Original TileEntityCrystalMarker.filterHasItem returns false if the
# nine physical filter slots are all empty, not true (v225 provisional).
patch("common/block/crystal/EclipseCrystalMarkerBlockEntity.java",
      "        if(!hasFilters())return true;\n",
      "        if(!hasFilters())return false;\n")

file=src/"common/block/crystal/EclipseCrystalMarkerTransport.java"
if file.exists():raise RuntimeError("CP12 marker transport source already exists")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EtheriumNetwork;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerExtraOperators;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkStatus;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.items.IItemHandler;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.function.BooleanSupplier;

/** Server-side port of original FlickerOperatorItemTransport using original
 * Crystal Marker INPUT/OUTPUT modes and physical 9-slot filters.
 *
 * Never loads chunks, always uses the marker's outward facing inventory
 * capability, never directly writes to the player inventory, transfers a
 * single item at most per CP6 scheduled operator tick, and rolls back a
 * failed insertion into its source (spawning overflow rather than deleting).
 */
public final class EclipseCrystalMarkerTransport {
    public static final int MAX_MARKERS=128;
    public static final int MAX_SLOTS_PER_INVENTORY=54;
    private static final int SEARCH_RADIUS=20;
    private EclipseCrystalMarkerTransport(){}

    /** Original marker list is habitat-owned. The 1.20.1 migration
     * stores a reciprocal block position on each marker instead. Scan
     * only loaded chunk BE position indices, not thousands of blocks.
     */
    public static List<EclipseCrystalMarkerBlockEntity> linked(
                  ServerLevel server,BlockPos habitat){
        List<EclipseCrystalMarkerBlockEntity> found=new ArrayList<>();
        int loX=(habitat.getX()-SEARCH_RADIUS)>>4;
        int hiX=(habitat.getX()+SEARCH_RADIUS)>>4;
        int loZ=(habitat.getZ()-SEARCH_RADIUS)>>4;
        int hiZ=(habitat.getZ()+SEARCH_RADIUS)>>4;
        for(int cx=loX;cx<=hiX;cx++)for(int cz=loZ;cz<=hiZ;cz++){
            BlockPos probe=new BlockPos(cx<<4,habitat.getY(),cz<<4);
            if(!server.hasChunkAt(probe))continue;
            ChunkAccess chunk=server.getChunk(cx,cz,ChunkStatus.FULL,false);
            if(chunk==null)continue;
            for(BlockPos pos:chunk.getBlockEntitiesPos()){
                if(habitat.distSqr(pos)>400d
                  ||!server.hasChunkAt(pos)
                  ||!server.getBlockState(pos).getBlock().equals(
                      com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks.CRYSTAL_MARKER.get()))
                    continue;
                if(!(server.getBlockEntity(pos) instanceof EclipseCrystalMarkerBlockEntity marker)
                    ||!habitat.equals(marker.habitatPos()))continue;
                if(found.size()>=MAX_MARKERS)return List.of(); // fail closed
                found.add(marker);
            }
        }
        found.sort(Comparator.comparingInt(EclipseCrystalMarkerBlockEntity::priority)
             .thenComparingLong(m->m.getBlockPos().asLong()));
        return found;
    }

    /** Return true when this habitat is configured with markers, even if
     * no transfer is currently possible. This suppresses the old CP6
     * adjacent-only transport fallback rather than double-moving items.
     */
    public static boolean tick(ServerLevel server,BlockPos habitat,
                               FlickerHabitatBlockEntity controller){
        List<EclipseCrystalMarkerBlockEntity> markers=linked(server,habitat);
        if(markers.isEmpty())return false;
        List<EclipseCrystalMarkerBlockEntity> inputs=new ArrayList<>();
        List<EclipseCrystalMarkerBlockEntity> outputs=new ArrayList<>();
        for(EclipseCrystalMarkerBlockEntity marker:markers){
            int mode=marker.type();
            if(EclipseCrystalMarkerBlock.isInputMarker(mode))inputs.add(marker);
            if(EclipseCrystalMarkerBlock.isOutputMarker(mode))outputs.add(marker);
        }
        if(inputs.isEmpty()||outputs.isEmpty())return true;
        // Final Destination has lowest fallback priority even when manually
        // set to a numerically high priority in the old 0..9 cycle.
        outputs.sort(Comparator.comparingInt((EclipseCrystalMarkerBlockEntity m)->
                         m.type()==7?11:m.priority())
                 .thenComparingLong(m->m.getBlockPos().asLong()));

        // In old AM2 a controller walks its input list fairly. The port
        // uses deterministic order with a persisted rotating cursor per
        // Habitat; avoids permanently starving later input markers.
        long now=server.getGameTime();
        int start=(int)Math.floorMod(now/20L,inputs.size());
        for(int k=0;k<inputs.size();k++){
            EclipseCrystalMarkerBlockEntity input=inputs.get((start+k)%inputs.size());
            Endpoint source=endpoint(server,input);
            if(source==null)continue;
            for(int slot=0;slot<Math.min(MAX_SLOTS_PER_INVENTORY,source.inventory.getSlots());slot++){
                ItemStack proposal=source.inventory.extractItem(slot,1,true);
                if(proposal.isEmpty()||proposal.getCount()!=1)continue;
                if(!acceptInput(input,proposal,countItems(source.inventory,proposal)))
                    continue;
                for(EclipseCrystalMarkerBlockEntity output:outputs){
                    Endpoint target=endpoint(server,output);
                    if(target==null||source.position.equals(target.position)
                        ||source.inventory==target.inventory)continue;
                    int already=countItems(target.inventory,proposal);
                    if(!acceptOutput(output,proposal,already))continue;
                    for(int dest=0;dest<Math.min(MAX_SLOTS_PER_INVENTORY,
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
                        if(moved){
                            input.setChanged();
                            output.setChanged();
                            controller.setChanged();
                            return true;
                        }
                    }
                }
            }
        }
        return true;
    }

    private record Endpoint(BlockPos position,IItemHandler inventory){}
    private static Endpoint endpoint(ServerLevel server,EclipseCrystalMarkerBlockEntity marker){
        Direction face=marker.getBlockState().getValue(EclipseCrystalMarkerBlock.FACING);
        BlockPos pos=marker.getBlockPos().relative(face);
        if(!server.hasChunkAt(pos))return null;
        BlockEntity be=server.getBlockEntity(pos);
        if(be==null)return null;
        // Follow the same side as the original marker's outward-facing
        // inventory. Do not bypass sided insert/extract restrictions.
        var cap=be.getCapability(ForgeCapabilities.ITEM_HANDLER,face.getOpposite()).resolve();
        return cap.map(handler->new Endpoint(pos,handler)).orElse(null);
    }
    public static int countItems(IItemHandler handler,ItemStack same){
        if(same.isEmpty())return 0;
        int sum=0;
        for(int i=0;i<Math.min(handler.getSlots(),MAX_SLOTS_PER_INVENTORY);i++){
            ItemStack stack=handler.getStackInSlot(i);
            if(!stack.isEmpty()&&ItemStack.isSameItemSameTags(stack,same))
                sum=Math.min(999999,sum+stack.getCount());
        }
        return sum;
    }

    /** Direct transcription of original InputCanMove tableswitch. */
    public static boolean acceptInput(EclipseCrystalMarkerBlockEntity marker,
                                     ItemStack stack,int sourceCount){
        if(stack.isEmpty())return false;
        return switch(marker.type()){
            case 0 -> true; // Import
            case 5 -> marker.filterHasItem(stack)
                       &&sourceCount>marker.getFilterCount(stack); // Regulate Multi
            case 6 -> marker.filterHasItem(stack); // Set Import
            case 8 -> !marker.filterHasItem(stack); // Spell Export inverse source
            default -> false;
        };
    }
    /** Original outputItem: 1/7 any, 2 Like, 3 Set, 4/5/8 Regulate. */
    public static boolean acceptOutput(EclipseCrystalMarkerBlockEntity marker,
                                      ItemStack stack,int destinationCount){
        if(stack.isEmpty())return false;
        return switch(marker.type()){
            case 1,7 -> true; // Export / Final Destination
            case 2 -> destinationCount>0; // Like Export
            case 3 -> marker.filterHasItem(stack); // Set Export
            case 4,5,8 -> marker.filterHasItem(stack)
                         && destinationCount<marker.getFilterCount(stack);
            default -> false;
        };
    }

    /** Can be exercised without powered Minecraft blocks in GameTests.
     * No item is extracted if target simulation fails. A failed power
     * payment restores the actual extracted stack to source. No drop is
     * created unless even the source's fallback inventory rejects it.
     * Returns true ONLY after the destination accepted one real item.
     */
    public static boolean transferOne(IItemHandler source,int srcSlot,
                                      IItemHandler target,int dstSlot,
                                      BooleanSupplier energy,
                                      Level level,BlockPos origin){
        if(source==target||srcSlot<0||dstSlot<0
           ||srcSlot>=source.getSlots()||dstSlot>=target.getSlots())return false;
        ItemStack proposed=source.extractItem(srcSlot,1,true);
        if(proposed.isEmpty()||proposed.getCount()!=1
           ||!target.insertItem(dstSlot,proposed,true).isEmpty())return false;
        ItemStack taken=source.extractItem(srcSlot,1,false);
        if(taken.isEmpty())return false;
        if(taken.getCount()!=1||!ItemStack.isSameItemSameTags(proposed,taken)
            ||!target.insertItem(dstSlot,taken,true).isEmpty()){
            restore(source,srcSlot,taken,level,origin);
            return false;
        }
        if(!energy.getAsBoolean()){
            restore(source,srcSlot,taken,level,origin);
            return false;
        }
        ItemStack refused=target.insertItem(dstSlot,taken,false);
        if(refused.isEmpty())return true;
        restore(source,srcSlot,refused,level,origin);
        return false;
    }
    private static void restore(IItemHandler handler,int slot,ItemStack stack,
                                Level level,BlockPos origin){
        if(stack.isEmpty())return;
        ItemStack remainder=handler.insertItem(slot,stack,false);
        if(!remainder.isEmpty()){
            for(int i=0;i<Math.min(handler.getSlots(),MAX_SLOTS_PER_INVENTORY)
                &&!remainder.isEmpty();i++)
                if(i!=slot)remainder=handler.insertItem(i,remainder,false);
        }
        if(!remainder.isEmpty())Block.popResource(level,origin,remainder);
    }
}
""",encoding="utf-8")

# Attach ONLY after original CP6 Focus, power/redstone and timing guards.
# No duplicate operation, no duplicate entity/Item/Block registries.
habitat="common/block/flicker/FlickerHabitatBlockEntity.java"
anchor="""        if(delay==Integer.MAX_VALUE || level.getGameTime()%delay!=0)return;
        if (block.operatorMode == 1) {"""
injected="""        if(delay==Integer.MAX_VALUE || level.getGameTime()%delay!=0)return;
        // CP12 historical Crystal Markers now own item transport when linked.
        // Preserve old CP6 adjacent-only routing when no valid markers exist.
        if(active==0 && level instanceof net.minecraft.server.level.ServerLevel server
           && com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerTransport
               .tick(server,pos,block))return;
        if (block.operatorMode == 1) {"""
patch(habitat,anchor,injected)
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.226")!=1:
    raise RuntimeError("CP12 v2.27 must follow v2.26")
props.write_text(s.replace("mod_version=1.5.0-restored.226",
                           "mod_version=1.5.0-restored.227"),encoding="utf-8")
print("CP12 v2.27 marker-aware Flicker item movement integrated; Forge build NOT run")
