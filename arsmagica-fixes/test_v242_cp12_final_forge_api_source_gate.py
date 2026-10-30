#!/usr/bin/env python3
"""CP12 v2.42 completion candidate source gate. NOT Forge compilation.
The v2.41 gate ran before the final Forge API replacement; this
validator must run AFTER v2.42 and reject obsolete EnderTeleportEvent.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v242_cp12_final_forge_api_source_gate.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=base/"common/block/astral/EclipseAstralBarrierTeleportEvents.java"
s=p.read_text(encoding="utf-8")
checks={
 "Forge47_enderman_event":"EntityTeleportEvent.EnderEntity event" in s,
 "Forge47_enderpearl_event":"EntityTeleportEvent.EnderPearl event" in s,
 "actual_event_import":"import net.minecraftforge.event.entity.EntityTeleportEvent;" in s,
 "no_removed_event_import":"import net.minecraftforge.event.entity.living.EnderTeleportEvent;" not in s,
 "server_only_and_target":all(x in s for x in (
    "entity.level() instanceof ServerLevel server","event.getTargetX()",
    "event.getTargetY()","event.getTargetZ()","server.hasChunkAt(target)",
    "event.setCanceled(true);")),
 "secure_keystone_auth":"EclipseKeystoneAccess.authorized(player,barrier.runeCode())" in s,
 "actual_damage_after_cancel":"be.damageBlockedTeleport(entity)" in s,
 "final_version242":"mod_version=1.5.0-restored.242" in
                (root/"gradle.properties").read_text(encoding="utf-8"),
 "all_46_game_test_methods_present":sum(
    (p.read_text(encoding="utf-8").count("@GameTest("))
    for p in (base/"test").glob("EclipseCP12*GameTests.java"))==46,
}
report={"checkpoint":"CP12 v2.42 SOURCE CANDIDATE - FORGE NOT VERIFIED",
        "sourceChecks":checks,"gameTestsDefined":46,
        "gameTestsExecuted":0,"forgeCompiled":False,
        "artifacts":[],"runtimeApproved":False}
(root/"cp12_v242_api_completion_evidence.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("CP12 v2.42 source gate FAIL: "+", ".join(bad))
print("PASS CP12 v2.42 static Forge API and 46 GameTest definitions.")
print("CP12 runtime NOT PASS: run Java17 ForgeGradle then runGameTestServer.")
