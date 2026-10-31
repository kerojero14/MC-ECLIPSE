#!/usr/bin/env python3
"""CP14 v2.69 source-only follow-up gate for Astral CLIENT HUD + aura.
Preceded by full v2.67 static GUI/sound/BER source gate. This checks
that the new visible active signal is packet-only (never saved to
world), that particles are 100% client-only, correctly bounded and
low cost, and that 8 CP14 Forge GameTests are declared in main.

NOT proof of compilation, client rendering or executed tests.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v269_cp14_astral_aura_source_gate.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def source(p):return (base/p).read_text(encoding="utf-8")
be=source("common/block/astral/EclipseAstralBarrierBlockEntity.java")
block=source("common/block/astral/EclipseAstralBarrierBlock.java")
screen=source("client/gui/EclipseAstralBarrierScreen.java")
start=be.index("    @Override protected void saveAdditional(CompoundTag tag){")
finish=be.index("    @Override public void load(CompoundTag tag){",start)
saved=be[start:finish]
tests={
 "EclipseCP14VisualSoundGameTests.java":5,
 "EclipseCP14AstralAuraGameTests.java":3
}
actual={}
for name in tests:
 p=base/"test"/name
 actual[name]=p.read_text(encoding="utf-8").count("@GameTest(") if p.exists() else -1
checks={
 "version269":"mod_version=1.5.0-restored.269" in
              (root/"gradle.properties").read_text(encoding="utf-8"),
 "astral_server_power_not_saved":"cp14AstralActive" not in saved
     and 'active=tag.getBoolean("cp14AstralActive")' in be,
 "astral_packet_has_authoritative_active_boolean":
     'packet.putBoolean("cp14AstralActive",active)' in be
     and "public CompoundTag getUpdateTag()" in be,
 "astral_client_ticker_registered":
     "EclipseAstralBarrierBlockEntity::clientTick" in block
     and "EclipseAstralBarrierBlockEntity::serverTick" in block,
 "astral_particle_client_only_and_bounded":
     "public static void clientTick(" in be
     and "!level.isClientSide()" in be
     and "!barrier.auraVisible()" in be
     and "!barrier.active()" in be
     and "for(int i=0;i<8;i++)" in be
     and "Math.floorMod(tick+pos.hashCode(),10L)" in be
     and "ParticleTypes.ENCHANT" in be,
 "real_HUD_displays_server_packet_state":
     'menu.cp14Owner()' in screen
     and 'barrier.active()?"ACTIVE":"OFF"' in screen,
 "8_main_source_CP14_Forge_tests_DEFINED":actual==tests
     and sum(actual.values())==8
}
report={"checkpoint":"CP14 phase 1 v2.69 SOURCE",
        "checks":checks,
        "ForgeGameTestMethodsDefined":8,
        "GameTestsActuallyRun":0,
        "GraphicalAuraVerified":False,
        "ForgeBuildVerified":False,
        "ClientSmokeVerified":False,
        "originalAssetPackAvailable":True}
(root/"cp14_v269_astral_aura_source_evidence.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[n for n,yes in checks.items() if not yes]
if bad:raise SystemExit("CP14 v2.69 SOURCE GATE FAILED: "+", ".join(bad))
print("PASS CP14 v2.69 source, 8 Forge GameTest methods DEFINED, zero executed")
