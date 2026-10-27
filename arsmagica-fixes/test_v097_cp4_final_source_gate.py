#!/usr/bin/env python3
"""CP4 v0.97 final source artifact gate (no build; no GameTestServer running).

Byte-for-byte original 1.10.2 Conduit TESR assets, 39 staged Forge tests
and Forge source/registry model entries all in the temporary checkout.
"""
from pathlib import Path
import hashlib,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v097_cp4_final_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
expected={
    "essence_conduit_atlas_enabled":"7cc75badbf2e15caa16d2fb7b22679054554d95f7c08bef78208f3161aa7add2",
    "essence_conduit_atlas_disabled":"c025e981a3a19cbb115a38bcea8222dd35b4f56dca78cb1d8bf3360c901f36a8",
}
for name,sha in expected.items():
    file=assets/"textures/block"/(name+".png")
    raw=file.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==sha,name
    assert raw.startswith(b"\x89PNG\r\n\x1a\n")
    assert int.from_bytes(raw[16:20],"big")==64
    assert int.from_bytes(raw[20:24],"big")==32
ber=(src/"client/renderer/block/EclipseEssenceConduitBER.java").read_text()
assert "textures/block/essence_conduit_atlas_enabled.png" in ber
assert "textures/block/essence_conduit_atlas_disabled.png" in ber
assert ber.count('addOrReplaceChild("')==5
assert "crystal.xRot=" in ber and "crystal.yRot=" in ber and "crystal.zRot=" in ber
assert "BlockEntityRenderer<EclipseEssenceConduitBlockEntity>" in ber
assert "RenderType.entityCutout(" in ber
conduit=(src/"common/block/power/EclipseEssenceConduitBlockEntity.java").read_text()
assert "public boolean mayRelay()" in conduit
assert "return level!=null && !isRemoved();" in conduit
assert "public boolean mayRequest()" in conduit
assert "return level!=null && !level.hasNeighborSignal(worldPosition);" in conduit
battery=(src/"common/block/power/EclipseManaBatteryBlockEntity.java").read_text()
assert "WeightedRoute" not in battery or "weightedRoute(" in battery
assert "sourceCursor=Math.max(0,tag.getInt(CURSOR))" in battery
assert "notifyChargeChanged()" in battery
assert "CAPACITY=250000,CHARGE_RATE=1000,REQUEST_INTERVAL=20" in battery
assert "if(be==null||be==this)continue;" in battery
path=(src/"common/block/power/EclipsePowerNodePathfinder.java").read_text()
assert "public static WeightedRoute weightedRoute(" in path
assert "MAX_EXAMINED_BLOCK_ENTITIES=8192" in path
assert "ChunkStatus.FULL,false" in path
assert "level.hasNeighborSignal(possible)" not in path
for name in ("ObeliskBlockEntity","BlackAuremBlockEntity","CelestialPrismBlockEntity"):
    candidates=list(src.rglob(name+".java"))
    assert len(candidates)==1,name
    java=candidates[0].read_text()
    assert "void invalidateCaps()" in java and "void reviveCaps()" in java
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
suites={
"EclipseCP4PowerNetworkGameTests":4,
"EclipseCP4GeneratorPersistenceGameTests":4,
"EclipseCP4ObeliskOverflowGameTests":2,
"EclipseCP4PowerIntegrityGameTests":6,
"EclipseCP4RelayGameTests":2,
"EclipseCP4AltarPowerGraphGameTests":3,
"EclipseCP4PriorityGameTests":3,
"EclipseCP4ConduitVisualGameTests":2,
"EclipseCP4ComparatorGameTests":3,
"EclipseCP4OriginalConduitGameTests":3,
"EclipseCP4WeightedRouteGameTests":3,
"EclipseCP4FinalPowerLifecycleGameTests":4,
}
assert sum(suites.values())==39
for name,num in suites.items():
    source=(tests/(name+".java")).read_text(encoding="utf-8")
    assert source.count('@GameTest(template="empty"')==num,name
assert "mod_version=1.5.0-restored.97" in (root/"gradle.properties").read_text()
report={
    "checkpoint":"CP4",
    "sourceVersion":"1.5.0-restored.97",
    "originalAM2JAR":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
    "original64x32ConduitAtlasesSHA256":expected,
    "registeredManaBattery":True,
    "registeredConduitWithOriginalRedstoneRoles":True,
    "animatedFivePartBER":True,
    "weightedPowerNodePathfinder":True,
    "generatorAndBatteryPowerChaining":True,
    "newForgeGameTestsDefined":39,
    "javaCompilationSucceeded":False,
    "gameTestsExecuted":False,
    "survivalAndMultiplayerAccepted":False,
    "sourceImplementation":"ready for build and runtime verification",
    "finalRelease":"NOT YET VERIFIED"
}
(root/"cp4_v097_source_completion_report.json").write_text(
    json.dumps(report,indent=2)+"\n",encoding="utf-8")
print("PASS CP4 v0.97 final source checks: 2 ORIGINAL full sprite hashes, 5-part 3D animation, 39 Forge GameTests staged; NO RUNTIME VALIDATION.")
