#!/usr/bin/env python3
"""CP6 v1.27: source-only proof of historic Lure buffer and 34 GameTests.
Does not imply Forge compilation or actual server execution.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: test_v127_cp6_lure_energy_source.py arsmagica-upstream")
root=Path(sys.argv[1])
f=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker/FlickerLureBlockEntity.java"
s=f.read_text(encoding="utf-8")
game=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
cases=["EclipseCP6OriginalFlickerGameTests.java",
"EclipseCP6BaseHabitatGameTests.java","EclipseCP6HabitatSlotGameTests.java",
"EclipseCP6RealFlickersGameTests.java","EclipseCP6FlickerIntegrationGameTests.java",
"EclipseCP6HabitatMenuGameTests.java","EclipseCP6FlickerPersistenceGameTests.java",
"EclipseCP6LurePowerGameTests.java"]
checks={
  "historical_200_capacity":"CAPACITY=200" in s,
  "historical_5_charge_rate":"CHARGE_RATE=5" in s,
  "historical_20_tick_interval":"CHARGE_INTERVAL=20" in s,
  "charge_paid_by_network":"EtheriumNetwork.take(level,position,requested)" in s,
  "charge_never_overflows":"Math.min(CHARGE_RATE,CAPACITY-block.storedEtherium)" in s,
  "spawn_requires_20_buffer":"block.storedEtherium>=20" in s,
  "spawn_spends_buffer":"block.storedEtherium-=20;" in s,
  "buffer_persisted":'tag.putInt("cp6_lure_etherium",storedEtherium)' in s,
  "buffer_clamped_on_load":'Math.max(0,Math.min(CAPACITY,tag.getInt("cp6_lure_etherium")))' in s,
  "capture_clock_local":"if(++block.captureClock>=200)" in s,
  "34_staged_tests":sum((game/n).read_text(encoding="utf-8").count("@GameTest(") for n in cases)==34,
  "version_127":"mod_version=1.5.0-restored.127" in
    (root/"gradle.properties").read_text(encoding="utf-8")
}
bad=[k for k,v in checks.items() if not v]
if bad:raise RuntimeError("CP6 v127 source gate FAILED "+repr(bad))
(root/"cp6_v127_source_gate.json").write_text(json.dumps({
  "checks":checks,"forge_game_tests_defined":34,"forge_game_tests_executed":0,
  "java17_forge_build_passed":False,"survival_confirmed":False,
  "cp6_release_accepted":False
},indent=2)+"\n",encoding="utf-8")
print("PASS CP6 v1.27 static gate: original 200/5/20 Lure buffer and 34 unrun Forge GameTests")
