#!/usr/bin/env python3
"""CP6 v1.19 reconcile Fishing's original redstone requirement with Habitat
operator controls and Lightning Jar timers.

1.10.2 FlickerOperatorFishing.DoOperation requires a powered redstone block,
and TimeBetweenOperation supports Lightning upgrade. Earlier CP6 source had
a 2000-tick AND signal gate inside Fishing, while the controller prevented
any action with a signal. This made it impossible to fish; mode 6 now has
the specific historical exception, and the owning Habitat enforces timing.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v119_cp6_fishing_redstone_cadence.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker"
hab=base/"FlickerHabitatBlockEntity.java"
s=hab.read_text(encoding="utf-8")
old="""        if(level.hasNeighborSignal(pos)){
            if(block.operatorMode==1 && block.operatorState.getBoolean("eclipse_flicker_has_light"))
                block.removeActiveLight();
            return;
        }"""
new="""        // Original Fishing DoOperation needs redstone power at the
        // habitat, even though the general controller disables other
        // modes while powered. Preserve this explicit per-mode rule.
        if(level.hasNeighborSignal(pos) && block.operatorMode!=6){
            if(block.operatorMode==1 && block.operatorState.getBoolean("eclipse_flicker_has_light"))
                block.removeActiveLight();
            return;
        }"""
if s.count(old)!=1:raise RuntimeError("v119 redstone block source drift")
s=s.replace(old,new,1)
anchor="""        if (active!=block.operatorMode) block.setOperatorMode(active);
        // All six adjacent Habitat slots"""
inject="""        if (active!=block.operatorMode) block.setOperatorMode(active);
        // Fishing must be redstone-powered according to its own
        // historical DoOperation contract, not merely the controller.
        if(active==6 && !level.hasNeighborSignal(pos))return;
        // All six adjacent Habitat slots"""
if s.count(anchor)!=1:raise RuntimeError("v119 mode selection drift")
s=s.replace(anchor,inject,1);hab.write_text(s,encoding="utf-8")
ops=base/"EclipseFlickerExtraOperators.java"
s=ops.read_text(encoding="utf-8")
old="        if (level.getGameTime()%2000!=0 || !level.hasNeighborSignal(origin))"
new="        if (!level.hasNeighborSignal(origin))"
if s.count(old)!=1:raise RuntimeError("v119 historical fishing inline cadence drift")
ops.write_text(s.replace(old,new,1),encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.118")!=1:raise RuntimeError("v119 requires v118")
props.write_text(v.replace("mod_version=1.5.0-restored.118",
                           "mod_version=1.5.0-restored.119"),encoding="utf-8")
print("PASS CP6 v1.19: Fishing redstone exception, original boosted intervals no longer blocked by 2000t internal gate")
