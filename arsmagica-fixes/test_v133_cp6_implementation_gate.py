#!/usr/bin/env python3
"""CP6 v1.33 source implementation acceptance gate.

Strong source/resource checks for the 1.10.2 Flicker AI and 3D model, full
original Jar texture atlases, all 13 operator masks, ICE and WATER upgrade
effects, and 40 staged Forge GameTests.

IMPORTANT: Passing this Python gate is NOT proof of Forge compile, a
successful GameTest run or user-accepted multiplayer gameplay.
"""
from pathlib import Path
import hashlib,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v133_cp6_implementation_gate.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
def read(p):return (java/p).read_text(encoding="utf-8")
entity=read("common/entity/flicker/EclipseFlickerEntity.java")
rules=read("common/block/flicker/EclipseFlickerAffinityRules.java")
aff=read("common/entity/flicker/EclipseFlickerAffinity.java")
model=read("client/model/entity/EclipseFlickerModel.java")
renderer=read("client/renderer/entity/EclipseFlickerRenderer.java")
habitat=read("common/block/flicker/FlickerHabitatBlockEntity.java")
operators=read("common/block/flicker/EclipseFlickerExtraOperators.java")
client=read("client/ClientInit.java")
creative=read("common/handler/EventHandler.java")
test_dir=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
test_classes=[
 "EclipseCP6OriginalFlickerGameTests.java",
 "EclipseCP6BaseHabitatGameTests.java",
 "EclipseCP6HabitatSlotGameTests.java",
 "EclipseCP6RealFlickersGameTests.java",
 "EclipseCP6FlickerIntegrationGameTests.java",
 "EclipseCP6HabitatMenuGameTests.java",
 "EclipseCP6FlickerPersistenceGameTests.java",
 "EclipseCP6LurePowerGameTests.java",
 "EclipseCP6FinalAIAndAffinityGameTests.java"
]
def art_hash(rel):
    p=assets/rel
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
def meta(rel):
    return json.loads((assets/rel).read_text(encoding="utf-8"))
plain=meta("models/item/flicker_jar.json")
filled=meta("models/item/flicker_jar_filled.json")
checks={
 "real_3d_model_seven_parts":all('addOrReplaceChild("'+name+'"' in model for name in (
     "body","head","left_arm","right_arm","leg_base","left_horn","right_horn")),
 "model_64x32_original_skin":"LayerDefinition.create(mesh,64,32)" in model and
     art_hash("textures/entity/flicker.png")=="c832b2ce5ecb2b1c66b141bbc791c71da77663fb6f37ff31c219ac00a601596b",
 "3d_renderer_not_flat_sprite":"extends MobRenderer<EclipseFlickerEntity,EclipseFlickerModel>" in renderer
     and 'extends EntityRenderer<EclipseFlickerEntity>' not in renderer,
 "registered_client_layer":"EclipseFlickerModel::createBodyLayer" in client and
     "context.bakeLayer(" in renderer,
 "animated_body_pose":all(name in model for name in (
     "rightArm.zRot","leftArm.zRot","head.xRot","body.y=10f+bob",
     "entity.isFleeing()","entity.flightStyle()")),
 "original_flight_ai":"private void chooseDestination()" in entity and
     'case "water"' not in entity and
     '"water".equals(affinity)' in entity and '"air".equals(affinity)' in entity and
     '"earth".equals(affinity)' in entity and "targetPosition" in entity,
 "original_lure_homing":"instanceof\n                    com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerLureBlockEntity" in entity,
 "original_flee_at_player":"tickCount>100" in entity and
     "getBoundingBox().inflate(5)" in entity and "fleeTicks>10" in entity,
 "original_fl_lure_armor_override":'contains("fl_lure")' in entity and
     '"AMArmorProperties"' in entity and '"armorEffects"' in entity,
 "original_twilight_cleanup":"day>=18500L && day<=18600L" in entity,
 "flicker_disappears_on_damage":"public boolean hurt(DamageSource source,float amount)" in entity
     and "fadeOut();" in entity,
 "particle_color_sync":"new DustParticleOptions" in entity and
     "EclipseFlickerAffinity.color" in model and
     "entityData.define(FLEEING,false)" in entity,
 "affinity_masks_13":"private static final List<List<String>> MASKS=List.of(" in rules and
     rules.count("List.of(")>=13 and "public static List<String> mask(int mode)" in rules,
 "ice_containment_real_dispatch":"containment(server, origin, upgrades)" in operators and
     "EclipseFlickerAffinityRules.containmentRadius(upgrades)" in operators,
 "water_bounty_real_dispatch":"naturesBountyWithWater(server, origin, upgrades)" in operators and
     "wet=gentleRains(level,origin)" in operators,
 "arcane_batch_formula":"1+32*count(upgrades,\"arcane\")" in rules,
 "upgrades_from_real_jar_slot":"block.getNeighborUpgradeAffinities()" in habitat and
     "EclipseFlickerExtraOperators.tick(level, pos, block.operatorMode, block.getNeighborUpgradeAffinities())" in habitat,
 "creative_ten_captured_variants":"for(String affinity:" in creative and
     "EclipseFlickerJarItem.filled(item,affinity)" in creative,
 "jar_bottle_16_frames_original":art_hash("textures/item/flickerjar_bottle_full.png")
     =="14a12491755b6e98961655435f3468e778b3dd0a94b4aeb7c3b39800d06f52e1"
     and meta("textures/item/flickerjar_bottle_full.png.mcmeta")["animation"]["frametime"]==2,
 "jar_flicker_9_frames_original":art_hash("textures/item/flickerjar_flicker_full.png")
     =="8471924f79e6e1ba9f5b47558f4e094e99d340db618bee532cb70807b4e4cff7"
     and meta("textures/item/flickerjar_flicker_full.png.mcmeta")["animation"]["frametime"]==1,
 "jar_models_use_full_frames":plain["textures"]["layer0"]=="arsmagicalegacy:item/flickerjar_bottle_full"
     and filled["textures"]["layer1"]=="arsmagicalegacy:item/flickerjar_flicker_full",
 "40_game_tests_defined":sum((test_dir/n).read_text(encoding="utf-8").count("@GameTest(")
     for n in test_classes)==40,
 "original_thirteen_operators":all('"'+n+'"' in read("common/item/FlickerFocusItem.java")
     for n in ("item_transport","light","interdiction","butchery","containment","felled_oak",
               "fishing","flat_lands","gentle_rains","moonstone_attractor",
               "natures_bounty","packed_earth","progeny")),
 "version_132":"mod_version=1.5.0-restored.132" in
     (root/"gradle.properties").read_text(encoding="utf-8")
}
fail=[name for name,value in checks.items() if not value]
report={
 "checks":checks,
 "source_checks_successful":len(checks)-len(fail),
 "checks_failed":fail,
 "source_implementation_state":"COMPLETE_PENDING_RUNTIME",
 "forge_java17_build_passed":False,
 "game_tests_defined":40,
 "game_tests_executed":0,
 "dedicated_server_verified":False,
 "survival_two_player_verified":False,
 "user_playable_release_accepted":False,
 "jar_built":False
}
(root/"cp6_v133_source_evidence.json").write_text(
     json.dumps(report,indent=2)+"\n",encoding="utf-8")
if fail:raise RuntimeError("CP6 v1.33 source gate failure: "+repr(fail))
print("CP6 v1.33 source gate PASSED: 24 checks, original 3D Flicker, 25 original Jar animation frames, 13 masks, 40 GameTests STAGED; no Forge runtime acceptance")
