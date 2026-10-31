#!/usr/bin/env python3
"""CP9 v1.72 static source acceptance: source paths/AI integration only.
Never represent this as a Forge compile, combat GameTest or Survival pass.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v172_cp9_boss_ai_source_gate.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
test=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP9BossAttackGameTests.java"
here=Path(__file__).resolve().parent
matrix=json.loads((here/"CP9_ORIGINAL_BOSS_AI_MATRIX_v169.json").read_text(encoding="utf-8"))
def code(relative):return (src/relative).read_text(encoding="utf-8")
ai=matrix["methods"]
files={name:code("common/entity/"+name+".java") for name in
    ("NatureGuardian","LightningGuardian","FireGuardian","EnderGuardian","AbstractBoss")}
bash=code("common/entity/ai/EclipseNatureShieldBashGoal.java")
bolt=code("common/entity/ai/EclipseLightningBoltStrikeGoal.java")
dive=code("common/entity/ai/EclipseFireDiveGoal.java")
protect=code("common/entity/ai/EclipseEnderProtectGoal.java")
rush=code("common/entity/ai/EnderRushGoal.java")
game=test.read_text(encoding="utf-8")

tiers={
    "air":"green","arcane":"green","earth":"blue","ender":"red",
    "fire":"red","ice":"red","life":"green","lightning":"green",
    "nature":"red","water":"blue"
}
loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/entities"
def loot_ok(boss,tier):
    doc=json.loads((loot/(boss+"_guardian.json")).read_text(encoding="utf-8"))
    if len(doc.get("pools",[]))!=2:return False
    first=doc["pools"][0]["entries"][0]
    second=doc["pools"][1]
    return (first.get("name")=="arsmagicalegacy:affinity_essence"
        and any(fn.get("function")=="minecraft:set_count" and
                fn.get("count",{}).get("min")==0 and
                fn.get("count",{}).get("max")==3
                for fn in first.get("functions",[]))
        and second.get("conditions")==[{"condition":"minecraft:killed_by_player"}]
        and second["entries"][0].get("name")=="arsmagicalegacy:infinity_orb"
        and json.loads(second["entries"][0]["functions"][0]["tag"]).get("arsmagicalegacy:skill_point")==
             "arsmagicalegacy:"+tier)

checks={
 "30_historical_ai_files_mapped":len(ai)==30 and len({x["original_class"] for x in ai})==30,
 "10_existing_guardian_classes_preserved":all(
    (src/"common/entity"/(name+".java")).is_file() for name in
    ("AirGuardian","ArcaneGuardian","EarthGuardian","EnderGuardian",
     "FireGuardian","IceGuardian","LifeGuardian","LightningGuardian",
     "NatureGuardian","WaterGuardian")),
 "no_fake_ai_parity_flags":all(x["status"] in
    ("existing","existing-adapted","new-v167","new-v168",
     "new-v169","historical-interface","original-noop") for x in ai),
 "nature_shield_bash_wired":'new EclipseNatureShieldBashGoal(this)' in files["NatureGuardian"]
    and 'enemy.push(away.x*4,0.325,away.z*4)' in bash
    and 'enemy.hurt(boss.damageSources().mobAttack(boss),2.0f)' in bash
    and 'boss.hasLineOfSight(enemy)' in bash,
 "lightning_strike_wired":'new EclipseLightningBoltStrikeGoal(this)' in files["LightningGuardian"]
    and 'boss.getRandom().nextFloat()<0.8f' in bolt
    and 'target.hurt(boss.damageSources().mobAttack(boss),3f)' in bolt
    and 'ParticleTypes.ELECTRIC_SPARK' in bolt,
 "fire_dive_nova_wired":'new EclipseFireDiveGoal(this)' in files["FireGuardian"]
    and 'nextAvailableTick=boss.tickCount+300' in dive
    and 'enemy.setSecondsOnFire(3)' in dive
    and 'ParticleTypes.FLAME' in dive,
 "fire_original_shield_and_heal":'p.hurt(damageSources().onFire(), 2f)' in files["FireGuardian"]
    and 'if(!level().isClientSide())heal(pAmount);' in files["FireGuardian"],
 "ender_protect_wired":'new EclipseEnderProtectGoal(this)' in files["EnderGuardian"]
    and 'getTicksSinceLastSuccessfulHit()<=40' in protect
    and 'MobEffectCategory.HARMFUL' in protect
    and 'lastSuccessfulHitTick=tickCount;' in files["EnderGuardian"],
 "server_only_offensive_damage":all('instanceof ServerLevel level' in x
    for x in (bash,bolt,dive,protect)),
 "boss_forge_gametests_defined":game.count("@GameTest(")==4
    and 'natureShieldBashActuallyKnocksAndDamages' in game
    and 'fireDiveNovaIsRealDamage' in game
    and 'enderProtectDispelsHarmfulNotBeneficial' in game,
 "ten_original_loot_tables":all(loot_ok(boss,tier) for boss,tier in tiers.items()),
 "ender_rush_historical_single_hit":'if(hitThisAction)return;' in rush
    and 'hitThisAction=true;' in rush
    and 'target.hurt(boss.damageSources().mobAttack(boss),15f)' in rush
    and '&& !target.isAlive()' in rush
    and 'boss.heal(200f)' in rush
    and 'nextReadyTick=boss.tickCount+60;' in rush
    and 'ticks<18 || ticks>30' in rush,
 "ender_rush_collision_and_server_guards":'instanceof ServerLevel level' in rush
    and 'level.hasChunkAt(dest)' in rush
    and 'level.noCollision(boss,boss.getBoundingBox().move(step))' in rush,
 "version_172":"mod_version=1.5.0-restored.172" in
    (root/"gradle.properties").read_text(encoding="utf-8")
}
out=root/"cp9_v172_static_source_gate.json"
out.write_text(json.dumps({
 "checkpoint":"CP9 source progress v1.72",
 "original_ai_inventory":len(ai),
 "historical_reference":"Mithion/ArsMagica2, not a newly re-read original 1.10.2 JAR",
 "java_gametests_defined":4,
 "java_gametests_run":0,
 "loot_tables_repaired":10,
 "rare_original_boss_equipment_drops_still_unimplemented":True,
 "forge_build_performed":False,
 "checks":checks
},indent=2)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("FAIL CP9 v1.72 source gate: "+", ".join(bad))
print("PASS CP9 v1.72 STATIC SOURCE GATE; 4 Forge GameTests defined, ZERO executed; NO build")
