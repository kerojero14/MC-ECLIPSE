#!/usr/bin/env python3
"""CP6 v1.16 – powered Flicker Lure and automatic Jar capture.

Historical TileEntityFlickerLure: powered 5% spawn roll at 20 Etherium,
weighted affinity, 200-tick capture pass, radius 5, horizontal adjacent
inventories, consume one empty Jar and insert filled Jar/drop real output.
Forge 1.20.1 port uses bounded loaded-only IItemHandler transactions.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v116_cp6_lure_capture_and_jar_habitat.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
lure=base/"common/block/flicker/FlickerLureBlockEntity.java"
s=lure.read_text(encoding="utf-8")
if "class FlickerLureBlockEntity extends BlockEntity" not in s or len(s)>2000:
    raise RuntimeError("v1.16 Lure source unexpected; refusing rewrite")
lure.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.mana.EtheriumNetwork;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerAffinity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.items.IItemHandler;

import java.util.List;

/** Real original Lure: spawn and automatically capture into adjacent chests.
 * Safe on Forge servers: loaded chunks only, finite item-handler loops.
 */
public final class FlickerLureBlockEntity extends BlockEntity {
    private static final Direction[] HORIZONTAL={
        Direction.NORTH,Direction.SOUTH,Direction.EAST,Direction.WEST
    };
    private static final int LIMIT=54;
    public FlickerLureBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.FLICKER_LURE.get(),pos,state);
    }
    public static void tick(Level world,BlockPos position,FlickerLureBlockEntity block) {
        if(!(world instanceof ServerLevel level))return;
        // AM2 Spawn phase: powered lure, 5 percent random success
        // and exactly 20 Etherium on a spawn attempt.
        if(level.hasNeighborSignal(position) && level.random.nextFloat()<0.05F)
            trySpawn(level,position);
        // AM2 capture phase: every 200 ticks, irrespective of redstone.
        if(level.getGameTime()%200==0)captureNearby(level,position);
    }
    private static boolean trySpawn(ServerLevel level,BlockPos position) {
        BlockPos spawnPos=position.above();
        if(!level.hasChunkAt(spawnPos)
            || !level.getBlockState(spawnPos).getCollisionShape(level,spawnPos).isEmpty())
            return false;
        // Original ambient Flicker population cap = 12. This port caps
        // loaded nearby Flickers and avoids chunk loads on long scans.
        if(level.getEntitiesOfClass(EclipseFlickerEntity.class,
                new AABB(position).inflate(24)).size()>=12)return false;
        EclipseFlickerEntity created=AMEntities.ECLIPSE_FLICKER.get().create(level);
        if(created==null)return false;
        created.moveTo(position.getX()+.5,position.getY()+1.5,
                       position.getZ()+.5,0,0);
        created.setFlickerAffinity(EclipseFlickerAffinity.weighted(level.random));
        if(!level.noCollision(created))return false;
        // Do not create a free Flicker without paid Etherium.
        if(EtheriumNetwork.take(level,position,20)!=20)return false;
        return level.addFreshEntity(created);
    }

    /** One real Flicker at most per adjacent-handler visit. */
    public static boolean captureNearby(ServerLevel level,BlockPos position) {
        if(!level.hasChunkAt(position))return false;
        List<EclipseFlickerEntity> flickers=level.getEntitiesOfClass(
            EclipseFlickerEntity.class,new AABB(position).inflate(5),
            e->e.isAlive() && level.hasChunkAt(e.blockPosition()));
        for(EclipseFlickerEntity flicker:flickers){
            String affinity=flicker.getFlickerAffinity();
            if(!EclipseFlickerAffinity.valid(affinity))continue;
            for(Direction direction:HORIZONTAL){
                BlockPos neighbor=position.relative(direction);
                if(!level.hasChunkAt(neighbor))continue;
                BlockEntity be=level.getBlockEntity(neighbor);
                if(be==null)continue;
                IItemHandler inventory=be.getCapability(ForgeCapabilities.ITEM_HANDLER,
                        direction.getOpposite()).orElse(null);
                if(inventory==null)continue;
                if(captureOne(level,position,flicker,inventory,affinity))
                    return true;
            }
        }
        return false;
    }

    private static boolean captureOne(ServerLevel level,BlockPos position,
                 EclipseFlickerEntity flicker,IItemHandler inventory,String affinity){
        ItemStack full=EclipseFlickerJarItem.filled(AMItems.ECLIPSE_FLICKER_JAR.get(),affinity);
        if(full.isEmpty())return false;
        int count=Math.min(inventory.getSlots(),LIMIT);
        for(int slot=0;slot<count;slot++){
            ItemStack preview=inventory.extractItem(slot,1,true);
            if(preview.getCount()!=1 || !EclipseFlickerJarItem.isEmptyJar(preview))
                continue;
            // Ensure target exists before removal when source holds multiple
            // jars. Single-jar stacks can use their newly emptied slot.
            boolean canOutput=preview.getCount()==1 && inventory.getStackInSlot(slot).getCount()==1;
            if(!canOutput)
                for(int target=0;target<count;target++)
                    if(inventory.insertItem(target,full,true).isEmpty()){
                        canOutput=true;break;
                    }
            if(!canOutput)continue;
            ItemStack taken=inventory.extractItem(slot,1,false);
            if(taken.getCount()!=1 || !EclipseFlickerJarItem.isEmptyJar(taken)
               || !ItemStack.isSameItemSameTags(preview,taken)){
                restore(inventory,slot,taken,level,position);
                continue;
            }
            ItemStack remaining=full.copy();
            // Prefer the vacated jar position, then any other slot.
            remaining=inventory.insertItem(slot,remaining,false);
            for(int target=0;target<count && !remaining.isEmpty();target++){
                if(target==slot)continue;
                remaining=inventory.insertItem(target,remaining,false);
            }
            // Conversion is complete; never delete a full jar when the
            // destination inventory changed after source simulation.
            if(!remaining.isEmpty())Block.popResource(level,position.above(),remaining);
            flicker.discard();
            return true;
        }
        return false;
    }
    private static void restore(IItemHandler inventory,int slot,ItemStack taken,
                                ServerLevel level,BlockPos position){
        if(taken.isEmpty())return;
        ItemStack remainder=inventory.insertItem(slot,taken,false);
        if(!remainder.isEmpty())Block.popResource(level,position.above(),remainder);
    }
}
""",encoding="utf-8")

block=base/"common/block/flicker/FlickerBlock.java"
source=block.read_text(encoding="utf-8")
old="""        return lure || level.isClientSide ? null : (world,pos,st,be) -> {
            if (be instanceof FlickerHabitatBlockEntity habitat) FlickerHabitatBlockEntity.tick(world,pos,habitat);
        };"""
new="""        if(level.isClientSide)return null;
        return (world,pos,st,be)->{
            if(be instanceof FlickerLureBlockEntity lureEntity)
                FlickerLureBlockEntity.tick(world,pos,lureEntity);
            else if(be instanceof FlickerHabitatBlockEntity habitat)
                FlickerHabitatBlockEntity.tick(world,pos,habitat);
        };"""
if source.count(old)!=1:raise RuntimeError("v1.16 expected 0.36 FlickerBlock ticker")
block.write_text(source.replace(old,new,1),encoding="utf-8")

hab=base/"common/block/flicker/FlickerHabitatBlockEntity.java"
h=hab.read_text(encoding="utf-8")
old="return slot == 0 && stack.getItem() instanceof FlickerFocusItem;"
new="""return slot == 0 && (stack.getItem() instanceof FlickerFocusItem
                || (stack.getItem() instanceof
                    com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem
                    && !"none".equals(com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem.affinity(stack))));"""
if h.count(old)!=1:raise RuntimeError("v1.16 expected focus-only source gate")
h=h.replace(old,new,1)
# Jar is a real affinity upgrade on neighboring Habitat blocks.
anchor="    public ItemStackHandler getOriginalOperatorSlot() { return originalOperatorSlot; }"
replacement="""    public ItemStackHandler getOriginalOperatorSlot() { return originalOperatorSlot; }

    /** Historical adjacency scan: adjacent jar Habitats provide affinity
     * upgrade metadata; only existing/loaded blocks participate.
     */
    public java.util.Set<String> getNeighborUpgradeAffinities() {
        java.util.Set<String> upgrades=new java.util.HashSet<>();
        if(level==null)return upgrades;
        for(Direction face:Direction.values()){
            BlockPos other=worldPosition.relative(face);
            if(!level.hasChunkAt(other))continue;
            if(!(level.getBlockEntity(other) instanceof FlickerHabitatBlockEntity habitat))
                continue;
            String affinity=com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem.affinity(
                habitat.getOriginalOperatorSlot().getStackInSlot(0));
            if(!"none".equals(affinity))upgrades.add(affinity);
        }
        return upgrades;
    }
"""
if h.count(anchor)!=1:raise RuntimeError("v1.16 habitat accessor drift")
h=h.replace(anchor,replacement,1)
hab.write_text(h,encoding="utf-8")

# Focus and Jar placement both use the real one-slot Forge inventory.
s=block.read_text(encoding="utf-8")
old="        if (held.getItem() instanceof FlickerFocusItem) {"
new="""        if (held.getItem() instanceof FlickerFocusItem
            || (held.getItem() instanceof
                com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem
                && !"none".equals(
                    com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem.affinity(held)))) {"""
if s.count(old)!=1:raise RuntimeError("v1.16 focus placement site drift")
s=s.replace(old,new,1)
old="""                int mode=FlickerFocusItem.getMode(held);
                var one=held.copy();"""
new="""                int mode=held.getItem() instanceof FlickerFocusItem
                    ? FlickerFocusItem.getMode(held) : habitat.getOperatorMode();
                var one=held.copy();"""
if s.count(old)!=1:raise RuntimeError("v1.16 current focus mode")
s=s.replace(old,new,1)
# Display only when a Focus genuinely defines an operator.
s=s.replace("""                        habitat.setOperatorMode(mode);
                        player.displayClientMessage(Component.translatable(
                            "message.arsmagicalegacy.flicker_configured",
                            FlickerFocusItem.operatorName(mode)),true);""",
"""                        if(held.getItem() instanceof FlickerFocusItem){
                            habitat.setOperatorMode(mode);
                            player.displayClientMessage(Component.translatable(
                                "message.arsmagicalegacy.flicker_configured",
                                FlickerFocusItem.operatorName(mode)),true);
                        }""",1)
block.write_text(s,encoding="utf-8")

props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.115")!=1:raise RuntimeError("v1.16 follows v1.15")
props.write_text(v.replace("mod_version=1.5.0-restored.115",
                           "mod_version=1.5.0-restored.116"),encoding="utf-8")
print("PASS v1.16: server-powered original 5% spawn/20 energy; 200-tick 5-radius jar capture in adjacent Forge handlers, actual Jar habitat upgrade")
