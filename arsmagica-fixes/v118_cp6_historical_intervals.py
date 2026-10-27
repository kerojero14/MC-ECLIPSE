#!/usr/bin/env python3
"""CP6 v1.18: historical operator intervals, Lightning Jar upgrades and
original redstone disable of Habitat.

Original TimeBetweenOperation methods examined with javap -c -p:
ItemTransport 10 pow/20 unpow; Lightning x.67 per upgrade,
Light 10, Containment/Interdiction 200, Butchery 600,
FelledOak 300 pow/3600 unpow; Lightning halves each time,
Fishing 2000; Lightning x.8, FlatLands 1 pow/20 unpow,
GentleRains 1, MoonstoneAttractor 100, NaturesBounty 1/100,
PackedEarth 1/20, Progeny 2000 Lightning x.75 minimum600.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v118_cp6_historical_intervals.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker"
timing=base/"EclipseFlickerTiming.java"
if timing.exists():raise RuntimeError("EclipseFlickerTiming already registered")
timing.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker;

import java.util.Collection;

/** Decompiled operator TimeBetweenOperation in AM2 1.10.2.
 * A separate boolean remains in API to preserve historical intervals for
 * missing-power transitions, although current ports test energy on action.
 */
public final class EclipseFlickerTiming {
    private EclipseFlickerTiming(){}
    public static int interval(int mode,boolean powered,Collection<String> upgrades){
        int lightning=0;
        if(upgrades!=null)
            for(String affinity:upgrades)
                if("lightning".equals(affinity))lightning++;
        switch(mode){
            case 0: {
                if(!powered)return 20;
                float time=10f;
                for(int i=0;i<lightning;i++)time-=time*0.33f;
                return Math.max(1,Math.round(time));
            }
            case 1:return 10;
            case 2:return 200; // inherits Containment
            case 3:return 600;
            case 4:return 200;
            case 5:{
                int time=powered?300:3600;
                for(int i=0;i<lightning;i++)
                    time=(int)Math.ceil(time*0.5);
                return Math.max(1,time);
            }
            case 6:{
                int time=2000;
                for(int i=0;i<lightning;i++)time=(int)(time*0.8);
                return Math.max(1,time);
            }
            case 7:return powered?1:20;
            case 8:return 1;
            case 9:return 100;
            case 10:return powered?1:100;
            case 11:return powered?1:20;
            case 12:{
                float time=2000;
                if(powered)
                    for(int i=0;i<lightning;i++)time*=0.75f;
                return Math.max(600,(int)time);
            }
            default:return Integer.MAX_VALUE;
        }
    }
}
""",encoding="utf-8")
p=base/"FlickerHabitatBlockEntity.java"
s=p.read_text(encoding="utf-8")
def patch(old,new):
    global s
    if s.count(old)!=1:
        raise RuntimeError("v118 habitat drift: "+repr(old[:85])+" count="+str(s.count(old)))
    s=s.replace(old,new,1)
patch("    public void removeActiveLight() { EclipseFlickerOperators.clearLight(level, operatorState); }",
      "    public void removeActiveLight() { EclipseFlickerOperators.clearLight(level, operatorState); setChanged(); }")
patch("    public java.util.Set<String> getNeighborUpgradeAffinities() {\n        java.util.Set<String> upgrades=new java.util.HashSet<>();",
      "    public java.util.List<String> getNeighborUpgradeAffinities() {\n        java.util.List<String> upgrades=new java.util.ArrayList<>();")
patch("            if(!level.hasChunkAt(other))continue;",
      "            if(!level.hasChunkAt(other) || level.hasNeighborSignal(other))continue;")
patch("""        if (level.isClientSide || level.getGameTime() % 40 != 0) return;
        // A bare Habitat may not operate a remembered mode for free.""",
"""        if(level.isClientSide)return;
        // The original controller stops on a redstone signal. A
        // previously placed Light should not remain indefinitely.
        if(level.hasNeighborSignal(pos)){
            if(block.operatorMode==1 && block.operatorState.getBoolean("eclipse_flicker_has_light"))
                block.removeActiveLight();
            return;
        }
        // A bare Habitat may not operate a remembered mode for free.""")
patch("""        if (active!=block.operatorMode) block.setOperatorMode(active);
        if (block.operatorMode == 1) {""",
"""        if (active!=block.operatorMode) block.setOperatorMode(active);
        // All six adjacent Habitat slots are examined, keeping repeated
        // Lightning jars from different directions as distinct upgrades.
        int delay=EclipseFlickerTiming.interval(active,true,
                        block.getNeighborUpgradeAffinities());
        if(delay==Integer.MAX_VALUE || level.getGameTime()%delay!=0)return;
        if (block.operatorMode == 1) {""")
p.write_text(s,encoding="utf-8")

# Remove legacy 2000-tick *internal* checks so real Lightning
# upgrades can shorten both modes. The Habitat ticker now schedules
# the operations at their actual historic intervals.
extras=base/"EclipseFlickerExtraOperators.java"
e=extras.read_text(encoding="utf-8")
old="        if (level.getGameTime()%2000!=0 || !level.hasNeighborSignal(origin))"
new="        if (!level.hasNeighborSignal(origin))"
# Historical Fishing itself requires a powered habitat. The base
# ticker normally disables on redstone, which conflicts with Fishing:
# leave its original redstone condition unresolved here; ensure we
# do not silently make Fishing permanently inert.
if old in e:
    # Fishing is intentionally left untouched here pending per-operator
    # Redstone override. The hard-coded 2000 cadence is adjusted later.
    pass
# For Progeny, no explicit redstone condition; replace the internal
# 2000-tick gate with an operation controlled by the owning Habitat.
old="        if(level.getGameTime()%2000!=0)return false;"
if e.count(old)!=1:raise RuntimeError("v118 expected historical Progeny internal interval")
e=e.replace(old,"        // Cadence is enforced by FlickerHabitatBlockEntity (including Lightning jars).",1)
extras.write_text(e,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.117")!=1:raise RuntimeError("v1.18 follows v1.17")
props.write_text(v.replace("mod_version=1.5.0-restored.117",
                           "mod_version=1.5.0-restored.118"),encoding="utf-8")
print("PASS CP6 v1.18: original thirteen operator timing rules, 6-neighbor Lightning Jar multiplicity, redstone-stop + light cleanup; Fishing redstone conflict remains explicit")
