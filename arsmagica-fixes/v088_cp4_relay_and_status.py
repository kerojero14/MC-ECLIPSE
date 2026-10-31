#!/usr/bin/env python3
"""CP4 v0.88 – efficient loaded-chunk Etherium relay discovery and user feedback.

Earlier pathfinding examined up to 21^3 world block positions for EVERY
relay in every 20-tick power request. It could stall multiplayer modpacks.
Use ONLY existing BlockEntity positions from already-loaded chunks instead;
never force-load or generate terrain to transfer magical power. The relay
still must be a real Essence Conduit, not powered by Redstone.

Empty-hand right click on batteries/conduits now displays server-authoritative
charge/type/links or relay status, with English/German translations. A
Crystal Wrench still receives its normal item use (Block.use returns PASS).
"""
from pathlib import Path
import json, sys

if len(sys.argv)!=2:raise SystemExit("Usage: v088_cp4_relay_and_status.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
path=src/"common/block/power/EclipsePowerNodePathfinder.java"
prior=path.read_text(encoding="utf-8")
for marker in ("BlockPos.betweenClosed(","MAX_RELAYS=96,MAX_HOPS=8",
               "EclipseEssenceConduitBlockEntity"):
    if marker not in prior:raise RuntimeError("CP4 pathfinder source drift: "+marker)
path.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.power;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.ChunkStatus;
import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.Set;

/**
 * Loaded-only wireless Etherium network.
 *
 * An endpoint connects directly at <=10 blocks or by a chain of physical,
 * redstone-unpowered Essence Conduits within 10 blocks of one another.
 *
 * Source positions and physical relay block entities are the persisted graph:
 * no dimension-wide static registry and no cross-world state leaks.
 * Iterate the chunk's EXISTING BlockEntity positions, never a 21^3
 * world-block scan. Chunks are NEVER generated or loaded for this search.
 *
 * Even abusive modded worlds have hard caps on relay hops, visited nodes
 * and examined block entities; exceeding any cap fails closed.
 */
public final class EclipsePowerNodePathfinder {
    public static final int RADIUS=10;
    private static final long RADIUS_SQ=(long)RADIUS*RADIUS;
    private static final int MAX_RELAYS=96, MAX_HOPS=8;
    private static final int MAX_EXAMINED_BLOCK_ENTITIES=8192;
    private EclipsePowerNodePathfinder(){}

    public static boolean connected(Level level, BlockPos source, BlockPos destination) {
        if(level==null || source==null || destination==null || source.equals(destination)
           || level.isClientSide() || !level.hasChunkAt(source)
           || !level.hasChunkAt(destination)) return false;
        if(source.distSqr(destination)<=RADIUS_SQ)return true;

        Set<BlockPos> visited=new HashSet<>();
        ArrayDeque<Hop> queue=new ArrayDeque<>();
        visited.add(source.immutable());
        queue.add(new Hop(source.immutable(),0));
        int examined=0;

        while(!queue.isEmpty()) {
            Hop current=queue.removeFirst();
            if(current.pos.distSqr(destination)<=RADIUS_SQ)return true;
            if(current.depth>=MAX_HOPS)continue;

            // Only 2–9 potentially loaded chunks, not 9,261 block states.
            int minChunkX=(current.pos.getX()-RADIUS)>>4;
            int maxChunkX=(current.pos.getX()+RADIUS)>>4;
            int minChunkZ=(current.pos.getZ()-RADIUS)>>4;
            int maxChunkZ=(current.pos.getZ()+RADIUS)>>4;
            for(int chunkX=minChunkX;chunkX<=maxChunkX;chunkX++){
                for(int chunkZ=minChunkZ;chunkZ<=maxChunkZ;chunkZ++){
                    // Check loaded state before requesting ChunkAccess;
                    // Level.getChunk(..., false) must not load/generate.
                    BlockPos probe=new BlockPos(chunkX<<4,current.pos.getY(),chunkZ<<4);
                    if(!level.hasChunkAt(probe))continue;
                    ChunkAccess chunk=level.getChunk(chunkX,chunkZ,ChunkStatus.FULL,false);
                    if(chunk==null)continue;

                    for(BlockPos possible:chunk.getBlockEntitiesPos()){
                        if(++examined>MAX_EXAMINED_BLOCK_ENTITIES)return false;
                        if(current.pos.distSqr(possible)>RADIUS_SQ
                           || visited.contains(possible))continue;
                        if(!level.getBlockState(possible).is(AMBlocks.ESSENCE_CONDUIT.get())
                           || level.hasNeighborSignal(possible)
                           || !(level.getBlockEntity(possible) instanceof EclipseEssenceConduitBlockEntity relay)
                           || !relay.mayRelay())continue;

                        if(possible.distSqr(destination)<=RADIUS_SQ)return true;
                        if(visited.size()>=MAX_RELAYS)return false;
                        BlockPos stable=possible.immutable();
                        if(visited.add(stable))
                            queue.addLast(new Hop(stable,current.depth+1));
                    }
                }
            }
        }
        return false;
    }

    private record Hop(BlockPos pos,int depth){}
}
""",encoding="utf-8")

def replace(rel,old,new):
    p=src/rel
    s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:
        raise RuntimeError("CP4 v0.88 status source drift "+rel+" count "+str(s.count(old)))
    p.write_text(s.replace(old,new,1),encoding="utf-8")

battery="common/block/power/EclipseManaBatteryBlockEntity.java"
replace(battery,
"""    public int getTotalStored(){
        int sum=0;for(int value:balances.values())sum+=value;return sum;
    }""",
"""    public int getTotalStored(){
        int sum=0;for(int value:balances.values())sum+=value;return sum;
    }
    /** Read-only status for the server-side empty-hand inspection. */
    public EtheriumType getActiveEtheriumType(){return dominantType();}""")

batteryBlock="common/block/power/EclipseManaBatteryBlock.java"
replace(batteryBlock,
"""import net.minecraft.core.BlockPos;""",
"""import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.BlockHitResult;""")
replace(batteryBlock,
"""    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}""",
"""    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}

    @Override
    public InteractionResult use(BlockState state,Level level,BlockPos pos,
                                 Player player,InteractionHand hand,BlockHitResult hit){
        // Do not swallow the Crystal Wrench or any other item's useOn().
        if(!player.getItemInHand(hand).isEmpty())return InteractionResult.PASS;
        if(!level.isClientSide()
           && level.getBlockEntity(pos) instanceof EclipseManaBatteryBlockEntity battery){
            player.displayClientMessage(Component.translatable(
                "message.arsmagicalegacy.mana_battery_status",
                battery.getTotalStored(),EclipseManaBatteryBlockEntity.CAPACITY,
                battery.getActiveEtheriumType().name(),
                battery.getLinkPositions().size(),
                level.hasNeighborSignal(pos) ? "ON":"OFF"
            ),true);
        }
        return InteractionResult.sidedSuccess(level.isClientSide());
    }""")

conduitBlock="common/block/power/EclipseEssenceConduitBlock.java"
replace(conduitBlock,
"""import net.minecraft.core.BlockPos;""",
"""import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;""")
replace(conduitBlock,
"""    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}""",
"""    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}

    @Override
    public InteractionResult use(BlockState state,Level level,BlockPos pos,
                                 Player player,InteractionHand hand,BlockHitResult hit){
        if(!player.getItemInHand(hand).isEmpty())return InteractionResult.PASS;
        if(!level.isClientSide()
           && level.getBlockEntity(pos) instanceof EclipseEssenceConduitBlockEntity relay){
            player.displayClientMessage(Component.translatable(
                "message.arsmagicalegacy.essence_conduit_status",
                relay.mayRelay() ? "ON":"OFF",EclipsePowerNodePathfinder.RADIUS
            ),true);
        }
        return InteractionResult.sidedSuccess(level.isClientSide());
    }""")

langs=root/"src/main/resources/assets/arsmagicalegacy/lang"
for locale,items in (
    ("en_us",{
        "message.arsmagicalegacy.mana_battery_status":"Mana Battery: %s/%s Etherium (%s), sources: %s, charging: %s",
        "message.arsmagicalegacy.essence_conduit_status":"Essence Conduit: %s | Relay range: %s blocks",
    }),
    ("de_de",{
        "message.arsmagicalegacy.mana_battery_status":"Mana-Batterie: %s/%s Etherium (%s), Quellen: %s, Laden: %s",
        "message.arsmagicalegacy.essence_conduit_status":"Essence Conduit: %s | Funkreichweite: %s Blöcke",
    }),
):
    p=langs/(locale+".json")
    d=json.loads(p.read_text(encoding="utf-8"))
    for k,v in items.items():
        if k in d:raise RuntimeError("Existing CP4 status language key: "+k)
        d[k]=v
    p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.87")!=1:
    raise RuntimeError("CP4 relay optimization requires installed v0.87")
props.write_text(s.replace("mod_version=1.5.0-restored.87",
                           "mod_version=1.5.0-restored.88"),encoding="utf-8")
print("PASS CP4 v0.88: loaded chunk-entity relay pathfinder, no chunk loading or 21^3 scanning; interactive energy/status via empty-hand rightclick")
