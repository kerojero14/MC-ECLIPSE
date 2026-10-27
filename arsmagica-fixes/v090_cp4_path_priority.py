#!/usr/bin/env python3
"""CP4 v0.90: shortest relayed Etherium path and fair same-tier generator input.

AM2 1.10.2 PowerNodeRegistry.tryPairNodes uses PowerNodePathfinder A* to
compute node paths. Prior v0.89 port only tested a boolean route, then used
unordered provider NBT/list iteration. This implementation exposes the
actual shortest hop count, prefers fewer physical relay hops, and rotates
sources within the SAME path distance to avoid permanent priority starvation.

No client-side transfer, no world chunk loading, no extra Etherium creation.
The round-robin cursor is persisted on the actual Mana Battery BlockEntity.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v090_cp4_path_priority.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace(path,old,new):
    file=src/path
    s=file.read_text(encoding="utf-8")
    if s.count(old)!=1:
        raise RuntimeError("CP4 v0.90 source drift "+path+" occurrences="+str(s.count(old))+" "+old[:120])
    file.write_text(s.replace(old,new,1),encoding="utf-8")

path="common/block/power/EclipsePowerNodePathfinder.java"
file=src/path
s=file.read_text(encoding="utf-8")
signature="    public static boolean connected(Level level, BlockPos source, BlockPos destination) {"
if s.count(signature)!=1:raise RuntimeError("v0.90 pathfinder missing v0.88 graph")
s=s.replace(signature,
"""    /** Number of Essence Conduit relay hops, 0 for a direct 10-block
     * connection, -1 when no loaded and unpowered path exists.
     * A shortest-path BFS is used, not the arbitrary first source in NBT.
     */
    public static int distanceInHops(Level level, BlockPos source, BlockPos destination) {""",1)
replacement=[
    ("|| !level.hasChunkAt(destination)) return false;",
     "|| !level.hasChunkAt(destination)) return -1;"),
    ("if(source.distSqr(destination)<=RADIUS_SQ)return true;",
     "if(source.distSqr(destination)<=RADIUS_SQ)return 0;"),
    ("if(current.pos.distSqr(destination)<=RADIUS_SQ)return true;",
     "if(current.pos.distSqr(destination)<=RADIUS_SQ)return current.depth;"),
    ("if(++examined>MAX_EXAMINED_BLOCK_ENTITIES)return false;",
     "if(++examined>MAX_EXAMINED_BLOCK_ENTITIES)return -1;"),
    ("if(possible.distSqr(destination)<=RADIUS_SQ)return true;",
     "if(possible.distSqr(destination)<=RADIUS_SQ)return current.depth+1;"),
    ("if(visited.size()>=MAX_RELAYS)return false;",
     "if(visited.size()>=MAX_RELAYS)return -1;"),
    ("""        return false;
    }

    private record Hop(BlockPos pos,int depth){}""",
     """        return -1;
    }

    /** Boolean form for altar/capability lookups; same fail-closed graph. */
    public static boolean connected(Level level,BlockPos source,BlockPos destination){
        return distanceInHops(level,source,destination)>=0;
    }

    private record Hop(BlockPos pos,int depth){}""")
]
for old,new in replacement:
    if s.count(old)!=1:raise RuntimeError("Pathfinder BFS source changed "+old[:70]+" occurrences="+str(s.count(old)))
    s=s.replace(old,new,1)
file.write_text(s,encoding="utf-8")

battery="common/block/power/EclipseManaBatteryBlockEntity.java"
replace(battery,
"""    private final Set<BlockPos> links=new HashSet<>();""",
"""    private final Set<BlockPos> links=new HashSet<>();
    private static final String CURSOR="cp4_generator_cursor";
    private int sourceCursor=0;

    /** Physical power source path; lower relay count wins. */
    public record SourceCandidate(BlockPos position,int relayHops,IEtheriumProvider provider) {}
    public int getSourceCursor(){return sourceCursor;}
    public void advanceSourceCursor(){
        sourceCursor=sourceCursor==Integer.MAX_VALUE?0:sourceCursor+1;
        setChanged();
    }""")

# Only replace the body of the historical battery's getBoundProviders method,
# keeping the surrounding @Override and all original capability wiring.
file=src/battery
s=file.read_text(encoding="utf-8")
start=s.index("    @Override public List<IEtheriumProvider> getBoundProviders(){")
end=s.index("    @Override public void bindProvider(BlockPos source){",start)
original=s[start:end]
for needle in ("getLinkPositions","getBoundProviders","EclipsePowerNodePathfinder.connected"):
    if needle=="getLinkPositions":continue
    if needle not in original:raise RuntimeError("Expected existing Battery provider gathering "+needle)
new="""    /** An active physical source graph in deterministic shortest-path order.
     * Old source links survive temporary chunk unload/redstone shutdown.
     * Validating the capability each request prevents stale BE handles.
     */
    public List<SourceCandidate> getSourceCandidates(){
        Level level=getLevel();
        if(level==null||level.isClientSide())return List.of();
        var helper=EtheriumHelper.instance();
        var candidates=new ArrayList<SourceCandidate>();
        for(BlockPos source:links){
            if(!level.hasChunkAt(source))continue;
            int hops=EclipsePowerNodePathfinder.distanceInHops(level,source,worldPosition);
            if(hops<0)continue;
            var be=level.getBlockEntity(source);
            if(be==null||be==this || be instanceof EclipseManaBatteryBlockEntity)continue;
            helper.getEtheriumProvider(be).ifPresent(provider->{
                if(provider.getType()!=null && provider.getAmount()>0)
                    candidates.add(new SourceCandidate(source,hops,provider));
            });
        }
        candidates.sort(Comparator.comparingInt(SourceCandidate::relayHops)
                           .thenComparingLong(c -> c.position().asLong()));
        return candidates;
    }
    @Override public List<IEtheriumProvider> getBoundProviders(){
        return getSourceCandidates().stream().map(SourceCandidate::provider).toList();
    }
"""
s=s[:start]+new+s[end:]
if "private static final String CURSOR=" not in s:raise RuntimeError("Cursor missing from Battery")
file.write_text(s,encoding="utf-8")
replace(battery,
"""        tag.putLongArray(LINKS,links.stream().mapToLong(BlockPos::asLong).toArray());""",
"""        tag.putLongArray(LINKS,links.stream().mapToLong(BlockPos::asLong).toArray());
        tag.putInt(CURSOR,sourceCursor);""")
replace(battery,
"""        links.clear();
        for(long packed:tag.getLongArray(LINKS)){""",
"""        sourceCursor=Math.max(0,tag.getInt(CURSOR));
        links.clear();
        for(long packed:tag.getLongArray(LINKS)){""")

registry="common/block/power/EclipsePowerNodeRegistry.java"
file=src/registry
s=file.read_text(encoding="utf-8")
marker="""        for(IEtheriumProvider source:battery.getBoundProviders()){"""
if s.count(marker)!=1:raise RuntimeError("Registry original source loop changed")
s=s.replace(marker,"""        // Shortest relayed route first; sources with the same hop count
        // are scheduled round-robin to avoid first-position starvation.
        var candidates=battery.getSourceCandidates();
        var ordered=new java.util.ArrayList<EclipseManaBatteryBlockEntity.SourceCandidate>();
        int start=0;
        while(start<candidates.size()){
            int end=start+1;
            int distance=candidates.get(start).relayHops();
            while(end<candidates.size()&&candidates.get(end).relayHops()==distance)end++;
            var tier=new java.util.ArrayList<>(candidates.subList(start,end));
            java.util.Collections.rotate(tier,-Math.floorMod(battery.getSourceCursor(),tier.size()));
            ordered.addAll(tier);
            start=end;
        }
        for(var candidate:ordered){
            IEtheriumProvider source=candidate.provider();""",1)
marker2="""        return total;
    }
}"""
if s.count(marker2)!=1:raise RuntimeError("Registry return marker changed")
s=s.replace(marker2,"""        // Advance once per successful request, not per source. Persist NBT
        // to preserve fair scheduling across server restarts.
        if(total>0)battery.advanceSourceCursor();
        return total;
    }
}""",1)
file.write_text(s,encoding="utf-8")

props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.89")!=1:
    raise RuntimeError("CP4 v0.90 requires v0.89")
props.write_text(s.replace("mod_version=1.5.0-restored.89","mod_version=1.5.0-restored.90"),encoding="utf-8")
print("PASS CP4 v0.90: original-inspired shortest-path energy priority, deterministic fair same-tier scheduling and persisted rotation NBT")
