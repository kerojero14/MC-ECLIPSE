#!/usr/bin/env python3
"""CP4 v0.95: squared-distance weighted PowerNode Pathfinder, 1.10.2 g()/h().

Original am2.power.PowerNodePathfinder javap:
  g(Vec3d a,Vec3d b) = a.squareDistanceTo(b)
  h(Vec3d a,Vec3d b) = a.squareDistanceTo(b)
Old v0.90 prioritized only relay count, not actual weighted distance.
Use a bounded Dijkstra shortest-path over physically loaded Conduit nodes;
the result is the exact minimal sum of squared edge distances for the
discovered node graph (A* with admissible h=0 rather than historical
non-admissible squared-distance h). Equal-cost tie => fewer relays, then
stable block-coordinate sorting. The old boolean and hop APIs remain.

Use this weighted path value to order candidate generators for Battery input.
"""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v095_cp4_weighted_astar.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
file=src/"common/block/power/EclipsePowerNodePathfinder.java"
s=file.read_text(encoding="utf-8")
anchor="    private record Hop(BlockPos pos,int depth){}"
if s.count(anchor)!=1 or "public static int distanceInHops(" not in s:
    raise RuntimeError("CP4 v0.95 pathfinder requires v0.90 shortest-hop graph")
addition=r"""
    /** Exact squared-distance cost of the best allowed loaded-node path.
     * A {@code null} route means unavailable, unloaded or bound exceeded.
     */
    public record WeightedRoute(int relayHops,long squaredDistance) {}
    private record WeightedHop(BlockPos pos,int hops,long cost) {}

    public static WeightedRoute weightedRoute(Level level,BlockPos source,BlockPos target){
        if(level==null||source==null||target==null||source.equals(target)
           ||level.isClientSide()||!level.hasChunkAt(source)
           ||!level.hasChunkAt(target))return null;

        java.util.PriorityQueue<WeightedHop> frontier=new java.util.PriorityQueue<>(
            java.util.Comparator.comparingLong(WeightedHop::cost)
                .thenComparingInt(WeightedHop::hops)
                .thenComparingLong(x->x.pos().asLong()));
        java.util.HashMap<BlockPos,Long> bestCost=new java.util.HashMap<>();
        bestCost.put(source.immutable(),0L);
        frontier.add(new WeightedHop(source.immutable(),0,0L));
        int examined=0;
        WeightedRoute bestTarget=null;

        while(!frontier.isEmpty()){
            WeightedHop current=frontier.remove();
            if(current.cost()!=bestCost.getOrDefault(current.pos(),Long.MAX_VALUE))
                continue;
            if(bestTarget!=null&&current.cost()>bestTarget.squaredDistance())
                break;
            long lastEdge=current.pos().distSqr(target);
            if(lastEdge<=RADIUS_SQ){
                long whole=current.cost()+lastEdge;
                if(bestTarget==null||whole<bestTarget.squaredDistance()
                    ||whole==bestTarget.squaredDistance()
                       &&current.hops()<bestTarget.relayHops())
                    bestTarget=new WeightedRoute(current.hops(),whole);
            }
            if(current.hops()>=MAX_HOPS)continue;
            int loX=(current.pos().getX()-RADIUS)>>4;
            int hiX=(current.pos().getX()+RADIUS)>>4;
            int loZ=(current.pos().getZ()-RADIUS)>>4;
            int hiZ=(current.pos().getZ()+RADIUS)>>4;
            for(int cx=loX;cx<=hiX;cx++){
                for(int cz=loZ;cz<=hiZ;cz++){
                    BlockPos probe=new BlockPos(cx<<4,current.pos().getY(),cz<<4);
                    if(!level.hasChunkAt(probe))continue;
                    ChunkAccess chunk=level.getChunk(cx,cz,ChunkStatus.FULL,false);
                    if(chunk==null)continue;
                    for(BlockPos candidate:chunk.getBlockEntitiesPos()){
                        if(++examined>MAX_EXAMINED_BLOCK_ENTITIES)return null;
                        long edge=current.pos().distSqr(candidate);
                        if(edge>RADIUS_SQ||edge==0)continue;
                        if(!level.getBlockState(candidate).is(AMBlocks.ESSENCE_CONDUIT.get())
                          ||!(level.getBlockEntity(candidate) instanceof EclipseEssenceConduitBlockEntity conduit)
                          ||!conduit.mayRelay())continue;
                        long newCost=current.cost()+edge;
                        if(bestTarget!=null&&newCost>=bestTarget.squaredDistance())
                            continue;
                        BlockPos stable=candidate.immutable();
                        if(newCost>=bestCost.getOrDefault(stable,Long.MAX_VALUE))
                            continue;
                        if(!bestCost.containsKey(stable)&&bestCost.size()>=MAX_RELAYS)
                            return null;
                        bestCost.put(stable,newCost);
                        frontier.add(new WeightedHop(stable,current.hops()+1,newCost));
                    }
                }
            }
        }
        return bestTarget;
    }

"""
s=s.replace(anchor,addition+anchor,1)
file.write_text(s,encoding="utf-8")

battery=src/"common/block/power/EclipseManaBatteryBlockEntity.java"
s=battery.read_text(encoding="utf-8")
def rep(old,new):
    global s
    if s.count(old)!=1:raise RuntimeError("CP4 battery weighted priority source drift "+old[:100]+" occurrences "+str(s.count(old)))
    s=s.replace(old,new,1)
rep(
"""    public record SourceCandidate(BlockPos position,int relayHops,IEtheriumProvider provider) {}""",
"""    public record SourceCandidate(BlockPos position,int relayHops,long squaredDistance,IEtheriumProvider provider) {}""")
rep(
"""            int hops=EclipsePowerNodePathfinder.distanceInHops(level,source,worldPosition);
            if(hops<0)continue;""",
"""            var route=EclipsePowerNodePathfinder.weightedRoute(level,source,worldPosition);
            if(route==null)continue;""")
rep(
"""                    candidates.add(new SourceCandidate(source,hops,provider));""",
"""                    candidates.add(new SourceCandidate(
                        source,route.relayHops(),route.squaredDistance(),provider));""")
rep(
"""        candidates.sort(Comparator.comparingInt(SourceCandidate::relayHops)
                           .thenComparingLong(c -> c.position().asLong()));""",
"""        candidates.sort(Comparator.comparingLong(SourceCandidate::squaredDistance)
                           .thenComparingInt(SourceCandidate::relayHops)
                           .thenComparingLong(c -> c.position().asLong()));""")
battery.write_text(s,encoding="utf-8")

registry=src/"common/block/power/EclipsePowerNodeRegistry.java"
s=registry.read_text(encoding="utf-8")
old="""            int distance=candidates.get(start).relayHops();
            while(end<candidates.size()&&candidates.get(end).relayHops()==distance)end++;"""
new="""            long distance=candidates.get(start).squaredDistance();
            while(end<candidates.size()&&candidates.get(end).squaredDistance()==distance)end++;"""
if s.count(old)!=1:raise RuntimeError("CP4 network priority grouping drift")
registry.write_text(s.replace(old,new,1),encoding="utf-8")

props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.94")!=1:raise RuntimeError("v0.95 requires v0.94")
props.write_text(s.replace("mod_version=1.5.0-restored.94",
                           "mod_version=1.5.0-restored.95"),encoding="utf-8")
print("PASS CP4 v0.95 weighted squared-distance route, fair equal-cost provider grouping, bounded loaded-chunk Dijkstra")
