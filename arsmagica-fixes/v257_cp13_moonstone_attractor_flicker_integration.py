#!/usr/bin/env python3
"""CP13 v2.57: Restore original Moonstone Attractor -> MeteorSpawnHelper
interaction, verified against original 1.10.2 JAR by javap:
 - PowerPerOperation=10 Etherium, interval=100 server ticks;
 - active attracted meteor target within 128 blocks (sq <= 16384);
 - landing random span becomes 4 blocks instead of standard 64.
 CP6 mode 9 was previously moving only dropped moonstone gems, which
 did not reproduce the real meteor-attraction mechanic. This source
 replaces that unrelated operation with a PAID 100-tick heartbeat and
 links the existing opt-in CP13 meteor event to those heartbeats.

Heartbeat TTL is bounded, dimension-specific, not persisted across
reloads, invalidated by lost focus, powered redstone or unloaded chunk.
CP13 safety whitelist expands naturally occurring grass/plants only.
No new chunk generation, no free mana, no client-side mutation.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v257_cp13_moonstone_attractor_flicker_integration.py upstream")
root=Path(sys.argv[1]);pkg="com/github/minecraftschurlimods/arsmagicalegacy"
base=root/"src/main/java"/pkg
path=base/"common/level/meteorite/EclipseMoonstoneAttractorNetwork.java"
path.parent.mkdir(parents=True,exist_ok=True)
if path.exists():raise RuntimeError("CP13 MoonstoneAttractorNetwork file collision")
path.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.level.meteorite;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import java.util.HashMap;
import java.util.Map;
import java.util.WeakHashMap;

/** Original FlickerOperatorMoonstoneAttractor accepts landing candidates
 * within 128 blocks; powered operation reaffirms every 100 ticks.
 * Saved data is intentionally NOT required: the original static list
 * also resets on server restart; the controller re-registers itself.
 * Weak world keys prevent stale dimensions holding entire levels live.
 */
public final class EclipseMoonstoneAttractorNetwork {
    public static final long ORIGINAL_RANGE_SQUARED=16384L;
    public static final int ORIGINAL_LANDING_SPAN=4;
    public static final int NORMAL_LANDING_SPAN=64;
    public static final int POWER_COST=10;
    public static final int OPERATION_INTERVAL=100;
    private static final long HEARTBEAT_TTL=201L;
    private static final Map<ServerLevel,Map<BlockPos,Long>> ACTIVE=
        new WeakHashMap<>();
    private EclipseMoonstoneAttractorNetwork(){}

    public static boolean configured(ServerLevel level,BlockPos pos){
        if(!level.hasChunkAt(pos)||level.hasNeighborSignal(pos))return false;
        if(!(level.getBlockEntity(pos) instanceof FlickerHabitatBlockEntity be)
           )return false;
        var control=be.getOriginalOperatorSlot().getStackInSlot(0);
        return !control.isEmpty()
            && control.getItem() instanceof FlickerFocusItem
            && FlickerFocusItem.getMode(control)==9;
    }
    /** Only the actual Etherium-paid mode-9 Flicker operation calls this.
     * Never register a manually remembered mode or an empty Habitat.
     */
    public static void pulse(ServerLevel level,BlockPos pos){
        if(!configured(level,pos))return;
        var map=ACTIVE.computeIfAbsent(level,k->new HashMap<>());
        if(map.size()>256)map.entrySet().removeIf(
            entry->level.getGameTime()-entry.getValue()>HEARTBEAT_TTL);
        if(map.size()>=256&&!map.containsKey(pos))return;
        map.put(pos.immutable(),level.getGameTime());
    }
    /** Select a real powered and loaded Habitat within 128 blocks
     * of the chosen player; deterministic nearest wins ties.
     */
    public static BlockPos nearest(ServerLevel level,BlockPos around){
        var map=ACTIVE.get(level);
        if(map==null)return null;
        long now=level.getGameTime();
        map.entrySet().removeIf(entry->
            now-entry.getValue()>HEARTBEAT_TTL
            ||!configured(level,entry.getKey()));
        BlockPos best=null;double sq=Double.MAX_VALUE;
        for(BlockPos point:map.keySet()){
            double distance=point.distSqr(around);
            if(distance>ORIGINAL_RANGE_SQUARED)continue;
            if(distance<sq||(distance==sq&&best!=null
                 &&point.asLong()<best.asLong())){
                best=point;sq=distance;
            }
        }
        return best;
    }
    public static int landingSpan(BlockPos attractor){
        return attractor==null?NORMAL_LANDING_SPAN:ORIGINAL_LANDING_SPAN;
    }
}
""",encoding="utf-8")

operators=base/"common/block/flicker/EclipseFlickerExtraOperators.java"
s=operators.read_text(encoding="utf-8")
start="    private static boolean moonstoneAttractor(ServerLevel level, BlockPos origin) {"
end="    private static boolean naturesBounty(ServerLevel level, BlockPos origin) {"
if s.count(start)!=1 or s.count(end)!=1:
 raise RuntimeError("CP13 v2.57 original CP6 MoonstoneAttractor method drift")
a=s.index(start);z=s.index(end,a)
replacement="""    /** CP13: original MoonstoneAttractor is a METEOR lure, not an
     * arbitrary dropped-gem magnet. Its 10 Etherium every 100 ticks
     * is billed by CP6 habitat timer, then emits a bounded heartbeat.
     */
    private static boolean moonstoneAttractor(ServerLevel level, BlockPos origin) {
        if (!com.github.minecraftschurlimods.arsmagicalegacy.common.level.meteorite
            .EclipseMoonstoneAttractorNetwork.configured(level,origin))return false;
        if (!energy(level,origin,originalOperationCost(9)))return false;
        com.github.minecraftschurlimods.arsmagicalegacy.common.level.meteorite
            .EclipseMoonstoneAttractorNetwork.pulse(level,origin);
        return true;
    }

"""
operators.write_text(s[:a]+replacement+s[z:],encoding="utf-8")

meteor=base/"common/level/meteorite/EclipseNightMeteorCycle.java"
s=meteor.read_text(encoding="utf-8")
old="""        ServerPlayer target=candidates.get(level.random.nextInt(candidates.size()));
        for(int attempt=0;attempt<10;attempt++){
            int x=target.blockPosition().getX()+level.random.nextInt(64)-32;
            int z=target.blockPosition().getZ()+level.random.nextInt(64)-32;"""
new="""        ServerPlayer target=candidates.get(level.random.nextInt(candidates.size()));
        // Original MeteorSpawnHelper first looks for an active paid
        // Moonstone Attractor at most 128 blocks from this mage.
        BlockPos attractor=EclipseMoonstoneAttractorNetwork.nearest(
            level,target.blockPosition());
        BlockPos center=attractor==null?target.blockPosition():attractor;
        int span=EclipseMoonstoneAttractorNetwork.landingSpan(attractor);
        for(int attempt=0;attempt<10;attempt++){
            int x=center.getX()+level.random.nextInt(span)-span/2;
            int z=center.getZ()+level.random.nextInt(span)-span/2;"""
if s.count(old)!=1:raise RuntimeError("CP13 meteor player-centered landing anchor drift")
s=s.replace(old,new,1)
old="""            if(!state.isAir()&&!state.is(BlockTags.BASE_STONE_OVERWORLD)
               &&!state.is(BlockTags.DIRT)&&!state.is(Blocks.SAND)
               &&!state.is(Blocks.GRAVEL)&&!state.is(Blocks.CLAY))
                return false;"""
new="""            // Grass blocks and naturally growing ground cover are
            // essential for forests; the prior whitelist rejected
            // all normal grass terrain, so events could never land.
            if(!state.isAir()&&!state.is(BlockTags.BASE_STONE_OVERWORLD)
               &&!state.is(BlockTags.DIRT)&&!state.is(Blocks.GRASS_BLOCK)
               &&!state.is(Blocks.GRASS)&&!state.is(Blocks.FERN)
               &&!state.is(Blocks.TALL_GRASS)&&!state.is(Blocks.LARGE_FERN)
               &&!state.is(BlockTags.FLOWERS)&&!state.is(Blocks.SAND)
               &&!state.is(Blocks.GRAVEL)&&!state.is(Blocks.CLAY))
                return false;"""
if s.count(old)!=1:raise RuntimeError("CP13 meteor impact natural terrain guard drift")
meteor.write_text(s.replace(old,new,1),encoding="utf-8")
version=root/"gradle.properties";v=version.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.256")!=1:
 raise RuntimeError("CP13 v2.57 after v2.56")
version.write_text(v.replace("mod_version=1.5.0-restored.256",
                             "mod_version=1.5.0-restored.257"),encoding="utf-8")
print("CP13 v2.57: original 128-block paid Moonstone Attractor heartbeat, 4-block meteor landing span, safer natural terrain; uncompiled")
