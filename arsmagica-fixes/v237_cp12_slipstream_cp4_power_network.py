#!/usr/bin/env python3
"""CP12 v2.37 – connect the Slipstream Generator to existing CP4
10-block/Conduit weighted Etherium network (not just six neighbors).
Sources are discovered only in already-loaded chunks within 96 blocks.
The existing CP4 shortest weighted route must pass; never pulls from
an unloaded or unconnected provider, never manufactures energy.
Server-side lift and the historical 0.25 Etherium per player per tick
are unchanged. Lookup is amortized to 20 ticks while in use.
This remains uncompiled until Forge runtime validation.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v237_cp12_slipstream_cp4_power_network.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/slipstream/EclipseSlipstreamGeneratorBlockEntity.java"
s=p.read_text(encoding="utf-8")
def change(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("CP12 v2.37 source drift "+repr(old[:95])+" count="+str(s.count(old)))
 s=s.replace(old,new,1)

change("    private double fuelFraction;",
"""    private double fuelFraction;
    public static final int POWER_SEARCH_RADIUS=96;
    private static final int MAX_PROVIDERS=64;
    private static final int MAX_SCANNED_BLOCK_ENTITIES=4096;
    private final java.util.ArrayList<BlockPos> networkSources=new java.util.ArrayList<>();
    private long lastPowerScan=-1L;
    public java.util.List<BlockPos> cachedNetworkSources(){
        return java.util.List.copyOf(networkSources);
    }
    private void refreshNetwork(ServerLevel server,BlockPos pos){
        networkSources.clear();
        var helper=EtheriumHelper.instance();
        java.util.ArrayList<java.util.Map.Entry<BlockPos,Long>> located=
            new java.util.ArrayList<>();
        int inspected=0;
        int radius=POWER_SEARCH_RADIUS;
        scan:
        for(int cx=(pos.getX()-radius)>>4;cx<=(pos.getX()+radius)>>4;cx++)
        for(int cz=(pos.getZ()-radius)>>4;cz<=(pos.getZ()+radius)>>4;cz++){
            BlockPos probe=new BlockPos(cx<<4,pos.getY(),cz<<4);
            if(!server.hasChunkAt(probe))continue;
            var chunk=server.getChunk(cx,cz,
                net.minecraft.world.level.chunk.ChunkStatus.FULL,false);
            if(chunk==null)continue;
            for(BlockPos source:chunk.getBlockEntitiesPos()){
                if(++inspected>MAX_SCANNED_BLOCK_ENTITIES)break scan;
                if(source.equals(pos)||source.distSqr(pos)>(long)radius*radius
                   ||!server.hasChunkAt(source))continue;
                // A consumer or a conduit is NOT an Etherium source.
                if(helper.getEtheriumProvider(server,source).resolve().isEmpty())
                    continue;
                var route=com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder
                    .weightedRoute(server,source,pos);
                if(route==null)continue;
                located.add(new java.util.AbstractMap.SimpleImmutableEntry<>(
                    source.immutable(),route.squaredDistance()));
            }
        }
        located.sort(java.util.Comparator
            .comparingLong((java.util.Map.Entry<BlockPos,Long> x)->x.getValue())
            .thenComparingLong(x->x.getKey().asLong()));
        for(var source:located){
            if(networkSources.size()>=MAX_PROVIDERS)break;
            networkSources.add(source.getKey());
        }
        lastPowerScan=server.getGameTime();
    }
""")
start="        // Find a provider adjacent to the ACTUAL block; no chunk loading"
end="        // 1 Etherium unit for four active player ticks."
i=s.find(start);j=s.find(end,i)
if i<0 or j<0 or s.count(start)!=1 or s.count(end)!=1:
 raise RuntimeError("CP12 slipstream provider anchor drift")
s=s[:i]+"""        // Physically routed CP4 network (including directly adjacent
        // providers) and NOT an imaginary global energy pool.
        if(lift.lastPowerScan<0||server.getGameTime()-lift.lastPowerScan>=20)
            lift.refreshNetwork(server,pos);
        var helper=EtheriumHelper.instance();
        for(BlockPos supply:lift.networkSources){
            if(!server.hasChunkAt(supply))continue;
            var option=helper.getEtheriumProvider(server,supply).resolve();
            if(option.isEmpty())continue;
            var provider=option.get();
            if(provider.getAmount()<=0)continue;
""" + s[j:]
# One original billing path, no extra consumption.
if s.count("provider.consume(server,pos,debit)")!=1:
 raise RuntimeError("CP12 Etherium debit unexpectedly duplicated")
if "for(Direction dir:Direction.values())" in s:
 raise RuntimeError("CP12 old adjacent-only route survived")
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.236")!=1:
 raise RuntimeError("CP12 v2.37 follows v2.36")
props.write_text(v.replace("mod_version=1.5.0-restored.236",
                           "mod_version=1.5.0-restored.237"),encoding="utf-8")
print("CP12 v2.37 Slipstream: CP4 conduit-routed real Etherium sources, cached 20-tick, no loaded chunks")
