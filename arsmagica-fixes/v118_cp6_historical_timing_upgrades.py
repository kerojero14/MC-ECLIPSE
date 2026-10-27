#!/usr/bin/env python3
"""CP6 v1.18: operator-specific original AM2 timing and nearby Lightning jars.

1.10.2 javap of FlickerOperator*.TimeBetweenOperation confirms base powered
intervals for all 13 modes, Lightning discount of ItemTransport/FelledOak/
Fishing/Progeny, and original unpowered mode intervals. This 1.20.1
implementation applies the POWERED schedule: energy debits still happen in
the operation, and only real adjacent jar items give Lightning upgrades.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit(
    "Usage: v118_cp6_historical_timing_upgrades.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker"
hab=src/"FlickerHabitatBlockEntity.java"
extra=src/"EclipseFlickerExtraOperators.java"
timing=src/"EclipseFlickerTiming.java"
if timing.exists():raise RuntimeError("v1.18 timing class already exists")
timing.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker;

/** 1.10.2 original TimeBetweenOperation for 13 Flicker operators.
 * The powered and unpowered values are preserved separately. Upgrades
 * are read from real neighboring filled Flicker Jar slots.
 */
public final class EclipseFlickerTiming {
    private EclipseFlickerTiming(){}
    public static int interval(int mode,boolean powered,int lightningUpgrades){
        int n=Math.max(0,Math.min(6,lightningUpgrades));
        return switch(mode){
            case 0 -> { // ItemTransport, 10 powered, 20 unpowered, -33% each Lightning
                if(!powered)yield 20;
                float t=10f;
                for(int i=0;i<n;i++)t-=t*.33f;
                yield Math.max(1,Math.round(t));
            }
            case 1 -> 10; // Light
            case 2,4 -> 200; // Interdiction inherited Containment
            case 3 -> 600; // Butchery
            case 5 -> { // FelledOak: 300 powered or 3600 unpowered; halves
                int t=powered?300:3600;
                for(int i=0;i<n;i++)t=(int)Math.ceil(t*.5d);
                yield Math.max(1,t);
            }
            case 6 -> { // Fishing: 2000, -20% per Lightning
                int t=2000;
                for(int i=0;i<n;i++)t=(int)(t*.8d);
                yield Math.max(1,t);
            }
            case 7 -> powered?1:20; // FlatLands
            case 8 -> 1; // GentleRains
            case 9 -> 100; // MoonstoneAttractor
            case 10 -> powered?1:100; // Nature's Bounty
            case 11 -> powered?1:20; // PackedEarth
            case 12 -> { // Progeny: -25% per Lightning, capped at 600
                float t=2000f;
                if(powered)for(int i=0;i<n;i++)t*=.75f;
                yield (int)Math.max(600f,t);
            }
            default -> -1;
        };
    }
}
""",encoding="utf-8")
s=hab.read_text(encoding="utf-8")
old="""    public static void tick(Level level, BlockPos pos, FlickerHabitatBlockEntity block) {
        if (level.isClientSide || level.getGameTime() % 40 != 0 || !block.hasInstalledFocus()) return;"""
new="""    public int getLightningUpgradeCount(){
        int count=0;
        for(String affinity:adjacentUpgradeAffinities())
            if("lightning".equals(affinity))count++;
        return count;
    }
    public int getOriginalOperationInterval(){
        return EclipseFlickerTiming.interval(operatorMode,true,getLightningUpgradeCount());
    }
    public static void tick(Level level, BlockPos pos, FlickerHabitatBlockEntity block) {
        if (level.isClientSide || !block.hasInstalledFocus()) return;
        int interval=block.getOriginalOperationInterval();
        if(interval<1 || level.getGameTime()%interval!=0)return;"""
if s.count(old)!=1:raise RuntimeError("v1.18 missing v1.13 ticker anchor")
hab.write_text(s.replace(old,new,1),encoding="utf-8")
s=extra.read_text(encoding="utf-8")
# Remove old hardcoded operation time gates from lower operator methods:
# the habitat scheduler now uses the real dynamic intervals.
old='if (level.getGameTime()%2000!=0 || !level.hasNeighborSignal(origin))'
new='if (!level.hasNeighborSignal(origin))'
if s.count(old)!=1:raise RuntimeError("v1.18 expected one Fishing hardcoded gate")
s=s.replace(old,new,1)
old='if(level.getGameTime()%2000!=0)return false;'
if s.count(old)!=1:raise RuntimeError("v1.18 expected one Progeny hardcoded gate")
s=s.replace(old,'// Timing comes from the Habitat operator scheduler (with Lightning).',1)
extra.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.117")!=1:
    raise RuntimeError("v1.18 requires v1.17")
props.write_text(v.replace("mod_version=1.5.0-restored.117","mod_version=1.5.0-restored.118"),encoding="utf-8")
print("CP6 v1.18: original per-mode timers, 6 adjacent jar affinities, four Lightning discounts; old 40-tick dispatcher removed")
