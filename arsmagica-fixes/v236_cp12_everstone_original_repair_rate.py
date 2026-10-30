#!/usr/bin/env python3
"""CP12 v2.36: original EverstoneRepairRate default = 180 ticks,
verified directly from user original 1.10.2 JAR:
am2.config.AMConfig constructor pushes sipush 180 into
general.EverstoneRepairRate; TileEntityEverstone initializes
reconstructMax = AMConfig.getEverstoneRepairRate().
The CP12 v223 100-tick guess was incorrect. Repair tests are updated
to wait beyond 180 active ticks.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v236_cp12_everstone_original_repair_rate.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/everstone/EclipseEverstoneBlockEntity.java"
s=p.read_text(encoding="utf-8")
old="public static final int RECONSTRUCT_TICKS=100;"
new="""// Original AMConfig's default general.EverstoneRepairRate is 180 ticks
    // (bytecode verified from 1.10.2-1.5.1-19). CP13 config can override.
    public static final int RECONSTRUCT_TICKS=180;"""
if s.count(old)!=1:raise RuntimeError("Everstone rate drift")
p.write_text(s.replace(old,new,1),encoding="utf-8")

p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12EverstoneGameTests.java"
s=p.read_text(encoding="utf-8")
old='@GameTest(template="empty",batch="eclipse_cp12_everstone",timeoutTicks=180)'
new='@GameTest(template="empty",batch="eclipse_cp12_everstone",timeoutTicks=260)'
if s.count(old)!=1:raise RuntimeError("Everstone recovery GameTest timeout drift")
s=s.replace(old,new,1)
old='h.runAfterDelay(135,()->{'
new='h.runAfterDelay(220,()->{'
if s.count(old)!=1:raise RuntimeError("Everstone recovery test wait drift")
p.write_text(s.replace(old,new,1),encoding="utf-8")

# Maintain the static source gate's immutable historic value claim.
p=root/"arsmagica-not-a-real-path"
# Existing CP12 source gate is in the repo, outside the upstream directory,
# so we do not change it here. Instead the integration workflow calls the
# v2.36 evidence test after the existing v2.24 test.
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.235")!=1:
    raise RuntimeError("v2.36 follows v2.35")
props.write_text(s.replace("mod_version=1.5.0-restored.235",
                           "mod_version=1.5.0-restored.236"),encoding="utf-8")
print("CP12 v2.36 Everstone original 180-tick repair default restored; no Forge test run")
