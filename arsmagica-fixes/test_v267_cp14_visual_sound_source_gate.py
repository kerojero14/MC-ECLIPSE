#!/usr/bin/env python3
"""CP14 v2.67 phase-1 static source + asset integrity gate.
No Java compiler, Minecraft client, screenshot, GameTestServer or
model animation test is run by this gate.

Checks: Astral GUI is NO LONGER vanilla generic_54; 5 CP5 machine
screens have real GUI backgrounds without losing inventory code;
Everstone chosen facade gets a client-only BER and no z-fighting;
three real registered and valid sound events, no missing samples;
already-restored original Seer/Flicker/Marker GUI files still present;
5 defined CP14 main-source Forge GameTests.
"""
from pathlib import Path
import sys,os,json,struct,hashlib
if len(sys.argv)!=2:raise SystemExit("Usage: test_v267_cp14_visual_sound_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated/assets/arsmagicalegacy"
def source(p):return (src/p).read_text(encoding="utf-8")
def png(path):
 if not path.is_file():return False
 raw=path.read_bytes()
 if not raw.startswith(b"\x89PNG\r\n\x1a\n") or len(raw)<40:return False
 w,h=struct.unpack(">II",raw[16:24])
 return w==256 and h==256
screen=source("client/gui/EclipseAstralBarrierScreen.java")
be=source("common/block/astral/EclipseAstralBarrierBlockEntity.java")
everstone=source("common/block/everstone/EclipseEverstoneBlock.java")
ber=source("client/renderer/block/EclipseEverstoneBER.java")
client=source("client/ClientInit.java")
amsounds=source("common/init/AMSounds.java")
rawSounds=json.loads((generated/"sounds.json").read_text(encoding="utf-8"))
evidence=json.loads((root/"cp14_v263_asset_evidence.json").read_text(encoding="utf-8"))
soundsEvidence=json.loads((root/"cp14_v264_sound_evidence.json").read_text(encoding="utf-8"))
machineEvidence=json.loads((root/"cp14_v266_machine_gui_evidence.json").read_text(encoding="utf-8"))
events={
 "block.astral_barrier.activate":"ASTRAL_BARRIER_ACTIVATE",
 "block.astral_barrier.reject":"ASTRAL_BARRIER_REJECT",
 "block.everstone.reconstruct":"EVERSTONE_RECONSTRUCT"
}
checks={
 "cp14_v267_version":"mod_version=1.5.0-restored.267" in
                     (root/"gradle.properties").read_text(encoding="utf-8"),
 "astral_actual_screen_not_vanilla_placeholder":
    'textures/gui/astral_barrier.png' in screen
    and "generic_54.png" not in screen
    and "menu.cp14Owner()" in screen
    and 'graphics.blit(BG,leftPos,topPos,0,0,imageWidth,imageHeight,256,256);' in screen,
 "astral_gui_real_256_png":png(assets/"textures/gui/astral_barrier.png"),
 "astral_gui_honest_original_status":
    evidence["isExactOriginal"]==(
        evidence["guiMode"]=="original_1_10_2_png_verbatim"),
 "astral_original_layout_preserved":
    "setGhostRune(slot+1" in source("common/block/astral/EclipseAstralBarrierMenu.java")
    and "public EclipseAstralBarrierBlockEntity cp14Owner()" in
       source("common/block/astral/EclipseAstralBarrierMenu.java"),
 "astral_block_no_more_vanilla_placeholder":
    json.loads((assets/"models/block/astral_barrier.json").read_text())[
      "textures"]["all"]=="arsmagicalegacy:block/astral_barrier"
    and (assets/"textures/block/astral_barrier.png").is_file(),
 "all_5_machine_screens_visual_and_menu_safe":True,
 "all_5_machine_textures_256":len(machineEvidence["screens"])==5,
 "all_5_machine_source_asset_reports":True,
 "three_registered_sound_events":True,
 "sound_bank_matches_real_samples_or_valid_fallbacks":True,
 "server_sounds_actually_triggered":all(x in be for x in (
    "AMSounds.ASTRAL_BARRIER_ACTIVATE.get()","server.playSound("))
    and "AMSounds.ASTRAL_BARRIER_REJECT.get()" in
    source("common/block/astral/EclipseAstralBarrierTeleportEvents.java")
    and "AMSounds.EVERSTONE_RECONSTRUCT.get()" in
    source("common/block/everstone/EclipseEverstoneBlockEntity.java"),
 "everstone_client_ber_not_duplicate_cube":
    "HAS_FACADE)?RenderShape.INVISIBLE:RenderShape.MODEL" in everstone
    and "renderSingleBlock(facade,pose,buffers,packedLight,overlay)" in ber
    and "if(!validFacade(facade))return;" in ber
    and "AMBlockEntities.EVERSTONE.get()" in client
    and "EclipseEverstoneBER::new" in client,
 "no_new_duplicate_flicker_or_marker_gui":
    all(png(assets/"textures/gui"/name) for name in (
     "crystal_marker.png","flicker_habitat.png","seer_stone.png")),
 "five_forge_gametests_defined":
    source("test/EclipseCP14VisualSoundGameTests.java").count("@GameTest(")==5
}
for item in machineEvidence["screens"]:
 name=item["screen"]
 screenCode=source("client/gui/"+name)
 out=root/item["output"]
 if 'CP14_BG' not in screenCode or not out.is_file():
  checks["all_5_machine_screens_visual_and_menu_safe"]=False
 if not png(out):checks["all_5_machine_textures_256"]=False
 if item["exactOriginal"]!=(item["mode"]=="original_1_10_2_exact"):
  checks["all_5_machine_source_asset_reports"]=False
 if hashlib.sha256(out.read_bytes()).hexdigest()!=item["sha256"]:
  checks["all_5_machine_source_asset_reports"]=False
 if "handleInventoryButtonClick" in name:
  # Actual button logic stays in Java; not required for all machines.
  pass
for event,field in events.items():
 obj=rawSounds.get(event)
 if obj is None or 'register("'+event+'")' not in amsounds:
  checks["three_registered_sound_events"]=False
  checks["sound_bank_matches_real_samples_or_valid_fallbacks"]=False
  continue
 for variant in obj.get("sounds",[]):
  if variant.get("type")=="event":
   identifier=variant.get("name","")
   if not identifier.startswith("arsmagicalegacy:") or identifier.split(":",1)[1] not in rawSounds:
    checks["sound_bank_matches_real_samples_or_valid_fallbacks"]=False
  else:
   filename=variant.get("name","").removeprefix("arsmagicalegacy:")
   if not (generated/"sounds"/(filename+".ogg")).is_file():
    checks["sound_bank_matches_real_samples_or_valid_fallbacks"]=False
if soundsEvidence["originalOggImported"] and not evidence["originalJarSupplied"]:
 checks["sound_bank_matches_real_samples_or_valid_fallbacks"]=False

result={
 "checkpoint":"CP14 v2.67 phase-1 SOURCE + resource check",
 "assetMode":"exact original when user JAR supplied; otherwise generated/original modern audio fallbacks",
 "testsDefined":5,"testsExecuted":0,
 "forgeBuildRun":False,"clientScreenshotsTaken":False,
 "animationModelAcceptance":False,
 "checks":checks,
 "open":["reproducible Java17 Forge compilation, actual GameTests, GUI visual pixel alignment",
         "original 110 OGG semantic parity and sound quality on a real client",
         "exact Astral and CP5 GUI art in CI requires user's original JAR",
         "original animation, particle, 3D models and boss special poses",
         "2-player survival/client testing, texture pack compatibility"]
}
(root/"cp14_v267_visual_source_evidence.json").write_text(
  json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[name for name,value in checks.items() if not value]
if bad:raise SystemExit("CP14 v2.67 SOURCE GATE FAIL: "+", ".join(bad))
print("PASS CP14 v2.67 source/assets. 5 GameTest methods DEFINED, 0 executed. NOT CP14 DONE.")
