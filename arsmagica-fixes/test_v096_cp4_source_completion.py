#!/usr/bin/env python3
"""CP4 source-implementation acceptance gate: 39 live Forge tests defined.

This gate checks that source/registry/resources are ACTUALLY installed after
the ordered v0.82-v0.96 overlays. Passing it is NOT a Forge Java compiler,
running GameTestServer, or Multiplayer/Survival gameplay acceptance.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v096_cp4_source_completion.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
res=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated/data/arsmagicalegacy"
power=src/"common/block/power"
important={
"mana_battery":power/"EclipseManaBatteryBlockEntity.java",
"relay":power/"EclipseEssenceConduitBlockEntity.java",
"graph":power/"EclipsePowerNodePathfinder.java",
"dispatch":power/"EclipsePowerNodeRegistry.java",
"model":src/"client/renderer/block/EclipseEssenceConduitBER.java",
"wrench":src/"common/item/CrystalWrenchItem.java",
"altar":src/"common/block/altar/AltarCoreBlockEntity.java",
}
code={k:f.read_text(encoding="utf-8") for k,f in important.items()}
for key,marker in (
 ("mana_battery","CAPACITY=250000,CHARGE_RATE=1000,REQUEST_INTERVAL=20"),
 ("mana_battery","notifyChargeChanged()"),
 ("mana_battery","record SourceCandidate("),
 ("mana_battery","weightedRoute(level,source,worldPosition)"),
 ("mana_battery","sourceCursor=Math.max(0,tag.getInt(CURSOR))"),
 ("mana_battery","void reviveCaps()"),
 ("relay","public boolean mayRelay()"),
 ("relay","public boolean mayRequest()"),
 ("relay","public int getChargeRate(){return 1;}"),
 ("relay","public boolean mayProvide(){return false;}"),
 ("graph","record WeightedRoute(int relayHops,long squaredDistance)"),
 ("graph","ChunkStatus.FULL,false"),
 ("graph","MAX_EXAMINED_BLOCK_ENTITIES=8192"),
 ("dispatch","Math.floorMod(battery.getSourceCursor(),tier.size())"),
 ("dispatch","CHARGE_RATE-total"),
 ("wrench","SAVED_DIM_KEY"),
 ("wrench","32L*32L"),
 ("altar","EclipsePowerNodePathfinder.connected(level,worldPosition,pos)"),
 ("model","LayerDefinition.create(definition,64,32).bakeRoot()"),
 ("model","crystal.xRot="),
 ("model","crystal.yRot="),
 ("model","crystal.zRot="),
):
    assert marker in code[key],(key,marker)
for material in ("blackaurem/BlackAuremBlockEntity.java",
                 "celestialprism/CelestialPrismBlockEntity.java",
                 "obelisk/ObeliskBlockEntity.java"):
    generator=(src/"common/block"/material).read_text(encoding="utf-8")
    assert "void invalidateCaps()" in generator,material
    assert "void reviveCaps()" in generator,material
for term in (
    "RegistryObject<EclipseManaBatteryBlock>",
    "RegistryObject<EclipseEssenceConduitBlock>",
):
    assert term in (src/"common/init/AMBlocks.java").read_text(),term
for term in (
    "BlockEntityType<EclipseManaBatteryBlockEntity>",
    "BlockEntityType<EclipseEssenceConduitBlockEntity>",
):
    assert term in (src/"common/init/AMBlockEntities.java").read_text(),term
client=(src/"client/ClientInit.java").read_text()
assert "registerBlockEntityRenderer(AMBlockEntities.ESSENCE_CONDUIT.get(), EclipseEssenceConduitBER::new)" in client
for name in ("mana_battery","essence_conduit"):
    assert (res/"models/item"/(name+".json")).is_file()
    assert (generated/"recipes"/(name+".json")).is_file()
    assert (generated/"loot_tables/blocks"/(name+".json")).is_file()
for name in ("essence_conduit_enabled","essence_conduit_disabled"):
    assert (res/"textures/block"/(name+".png")).is_file()
    j=json.loads((res/"models/block"/(name+".json")).read_text(encoding="utf-8"))
    assert len(j["elements"])==5
variants=json.loads((res/"blockstates/essence_conduit.json").read_text())["variants"]
assert len(variants)==12
assert all("powered=" in name and "facing=" in name for name in variants)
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
    assert source.count('@GameTest(template="empty"')==num,(name,num)
assert "mod_version=1.5.0-restored.96" in (root/"gradle.properties").read_text()
result={"cp":"CP4","version":"1.5.0-restored.96",
  "javaSourceAndDatapackInstalled":True,
  "newForgeGameTestMethodsAuthored":sum(suites.values()),
  "javaCompiled":False,"gameTestServerExecuted":False,
  "dedicatedServerRestartAccepted":False,"multiplayerAccepted":False,
  "releaseGate":"BLOCKED (no Forge runtime run)",
  "historicalPowerSystems":["mana_battery","essence_conduit","power_route",
   "power_source_priority","weighted_pathfinder","wrench","altar",
   "generator_revive","battery_chain","3d_renderer","comparator"]}
(root/"cp4_v096_source_completion_report.json").write_text(
  json.dumps(result,indent=2)+"\n",encoding="utf-8")
print("PASS CP4 source-layer installed, 39 real Forge GameTests staged; NO compilation/run/Survival acceptance claimed")
