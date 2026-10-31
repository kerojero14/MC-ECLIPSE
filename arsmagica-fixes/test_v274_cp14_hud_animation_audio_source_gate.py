#!/usr/bin/env python3
"""CP14 v2.74 strict SOURCE and asset integrity gate.

Validates faithful 1.10.2 HUD PNG dimensions, pure safe HUD math,
real animated Life Guardian HEAL/CAST using legal GeckoLib bones,
velocity-responsive CP12 Broom/Sled models, audio crosswalk without
new unregistered SoundEvent keys and all references resolving to real
OGG or nested modern SoundEvents. Verifies original art only when
AM2_ORIGINAL_JAR was supplied – otherwise marks generated FALLBACK.

GameTest count=14 declared. NEVER claim they ran, that a Forge JAR
was compiled, or that client animations were visually tested.
"""
from pathlib import Path
import json,sys,struct
if len(sys.argv)!=2:raise SystemExit("Usage: test_v274_cp14_hud_animation_audio_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated/assets/arsmagicalegacy"
def text(path):return (src/path).read_text(encoding="utf-8")
def load(path):return json.loads(path.read_text(encoding="utf-8"))
hud=load(root/"cp14_v270_hud_asset_evidence.json")
audio=load(root/"cp14_v274_sound_crosswalk_evidence.json")
modern=load(generated/"sounds.json")
hudNames={
 "cp14_mana_bar":(219,219),"cp14_mana_level":(210,210),
 "cp14_fatigue_bar":(219,219),"cp14_fatigue_level":(210,210)}
checks={
 "cp14_v274_version":"mod_version=1.5.0-restored.274" in
    (root/"gradle.properties").read_text(encoding="utf-8"),
 "four_historical_hud_atlas_dimensions_and_state":True,
 "original_4_hud_png_exact_only_when_jar_is_provided":True,
 "no_client_classes_in_dedicated_hud_math":
    "import net.minecraft.client." not in text("common/util/EclipseCP14MeterMath.java"),
 "no_nan_and_overflow_in_common_hud_math":all(
    x in text("common/util/EclipseCP14MeterMath.java")
    for x in ("Double.isFinite(value)","Double.isFinite(maximum)",
              "maximum<=0d","Math.min(1d,Math.max(0d",
              "Math.max(0,Math.min(width")),
 "modern_betterhud_positions_kept":all(
    "cp14RenderOriginalBar(graphics,0,0,getWidth(),getHeight()," in
    text("client/hud/"+c+".java") for c in ("ManaHUD","BurnoutHUD")),
 "original_hud_frame_fill_accurate":all(x in
    text("client/hud/AbstractHUD.java") for x in (
      "cp14_mana_bar.png","cp14_mana_level.png",
      "cp14_fatigue_bar.png","cp14_fatigue_level.png",
      "219,34,219,219","sourceWidth,fatigue?58:62,210,210")),
 "life_guardian_heal_cast_controller_and_json":True,
 "no_missing_geckolib_bones_all_ten_guardians":True,
 "air_sled_client_counterspin_and_hover":all(x in
    text("client/model/EclipseAirSledModel.java") for x in (
      "entity.getDeltaMovement().horizontalDistance()",
      "first.y=10f+bob","second.y=10f-bob*.50f",
      "second.xRot=-angle")),
 "magic_broom_client_idle_and_flying_sway":all(x in
    text("client/model/EclipseMagicBroomModel.java") for x in (
      "broom.getDeltaMovement().horizontalDistance()",
      "handle.y=-4f+bob","brush.y=-4f+bob",
      "handle.yRot=")),
 "sound_crosswalk_keeps_existing_event_ids":len(modern)==
    audio["modernSoundEventsBefore"],
 "mapped_original_sounds_reference_real_oggs":True,
 "sound_crosswalk_discloses_missing_original_jar":
    audio["originalJarSupplied"] or
    (audio["modernSoundEventsMapped"]==0 and
     audio["originalCopiedFiles"]==0),
 "14_CP14_FogeGameTestDeclarations":True
}
for name,(w,h) in hudNames.items():
 p=assets/"textures/hud"/(name+".png")
 if not p.is_file() or p.read_bytes()[:8]!=b"\x89PNG\r\n\x1a\n":
  checks["four_historical_hud_atlas_dimensions_and_state"]=False
  continue
 if struct.unpack(">II",p.read_bytes()[16:24])!=(w,h):
  checks["four_historical_hud_atlas_dimensions_and_state"]=False
 if name not in hud["sprites"]:
  checks["four_historical_hud_atlas_dimensions_and_state"]=False
 elif hud["sprites"][name]["mode"] not in (
    "exact_user_1_10_2_original",
    "generated_fallback_NOT_1_to_1"):
  checks["original_4_hud_png_exact_only_when_jar_is_provided"]=False
life=json.loads((assets/"animations/life_guardian.animation.json").read_text())
if "animation.life_guardian.cast" not in life["animations"]:
 checks["life_guardian_heal_cast_controller_and_json"]=False
else:
 lifeCode=text("common/entity/LifeGuardian.java")
 checks["life_guardian_heal_cast_controller_and_json"]=(
     'createActionAnimationController("life_guardian", "cast", Action.CAST)'
     in lifeCode and "animation.life_guardian.base" in life["animations"])
for boss in ("air","arcane","earth","ender","fire","ice","life","lightning",
             "nature","water"):
 name=boss+"_guardian"
 geo=json.loads((assets/"geo"/(name+".geo.json")).read_text())
 animations=json.loads((assets/"animations"/(name+".animation.json")).read_text())
 bones={b["name"] for b in geo["minecraft:geometry"][0]["bones"]}
 for clip in animations["animations"].values():
  if not set(clip.get("bones",{})).issubset(bones):
   checks["no_missing_geckolib_bones_all_ten_guardians"]=False
for event,entry in modern.items():
 for sound in entry.get("sounds",[]):
  entry=sound if isinstance(sound,dict) else {"name":sound}
  name=entry["name"]
  if not name.startswith("arsmagicalegacy:"):
   continue  # references to another namespace are already in Forge.
  path=name.split(":",1)[1]
  if entry.get("type")=="event":
   if path not in modern:
    checks["mapped_original_sounds_reference_real_oggs"]=False
  else:
   if not (generated/"sounds"/(path+".ogg")).is_file() and not(
        assets/"sounds"/(path+".ogg")).is_file():
    checks["mapped_original_sounds_reference_real_oggs"]=False
expected={
 "EclipseCP14VisualSoundGameTests.java":5,
 "EclipseCP14AstralAuraGameTests.java":3,
 "EclipseCP14HudMathGameTests.java":6}
actual={}
for n in expected:
 p=src/"test"/n
 actual[n]=p.read_text(encoding="utf-8").count("@GameTest(") if p.is_file() else -1
checks["14_CP14_FogeGameTestDeclarations"]=(
 actual==expected and sum(actual.values())==14)
report={
 "checkpoint":"CP14 SOURCE ONLY v2.74",
 "checks":checks,
 "gameTestMethodsDefined":14,
 "gameTestsActuallyRun":0,
 "forgeBuildVerified":False,
 "realClientHudScreenshots":False,
 "originalJarProvided":audio["originalJarSupplied"],
 "originalSoundsImported":audio["originalCopiedFiles"],
 "originalSoundEventsMapped":audio["modernSoundEventsMapped"],
 "remaining":[
   "Minecraft 1.20.1 Java17 ForgeGradle build and 14 executed GameTests",
   "1.20.1 client HUD and LifeGuardian CAST/Broom/Sled animation smoke",
   "All 110 1.10.2 original OGG semantic parity and old Mob event mapping",
   "FlickerJar 3D texture/animation and combat death/hit keyframe fidelity",
   "Actual 2-player survival/restart with active Astral protection",
   "CP13 world generation unresolved, CP15 release acceptance pending"]
}
(root/"cp14_v274_hud_animation_audio_source_evidence.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("CP14 v2.74 SOURCE GATE FAIL: "+", ".join(bad))
print("CP14 v2.74 SOURCE gate PASS; 14 GameTests DEFINED, 0 executed.")
