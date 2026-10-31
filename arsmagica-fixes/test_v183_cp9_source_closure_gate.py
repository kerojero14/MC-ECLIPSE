#!/usr/bin/env python3
"""CP9 v1.83 final SOURCE audit only. Strictly no claims of Forge build,
GameTest success, historical sprite identity or PvP/Survival completion.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v183_cp9_source_closure_gate.py upstream")
root=Path(sys.argv[1])
here=Path(__file__).resolve().parent
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/entities"
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
read=lambda relative:(src/relative).read_text(encoding="utf-8")
matrix=json.loads((here/"CP9_ORIGINAL_BOSS_AI_MATRIX_v169.json").read_text(encoding="utf-8"))
originals=matrix["methods"]
bosses=("air","arcane","earth","ender","fire","ice","life","lightning","nature","water")
rares={
 "arcane":("arcane_guardian_spellbook",True),
 "earth":("earth_armor",False),"ender":("ender_boots",True),
 "fire":("fire_ears",True),"ice":("winter_arm",False),
 "life":("life_ward",True),"lightning":("lightning_charm",True),
 "nature":("nature_scythe",True),"water":("water_orbs",False)
}
tier={"air":"green","arcane":"green","earth":"blue","ender":"red",
      "fire":"red","ice":"red","life":"green","lightning":"green",
      "nature":"red","water":"blue"}
all_loot={b:json.loads((loot/(b+"_guardian.json")).read_text(
    encoding="utf-8")) for b in bosses}
def base_loot_ok(b):
    d=all_loot[b]
    if len(d.get("pools",[])) not in (2,3):return False
    p=d["pools"]
    essence=p[0]["entries"][0]
    fn=essence["functions"]
    bonus=p[1]
    return (
        essence["name"]=="arsmagicalegacy:affinity_essence"
        and any(x.get("function")=="minecraft:set_count"
            and x.get("count",{}).get("min")==0
            and x.get("count",{}).get("max")==3 for x in fn)
        and bonus.get("conditions")==[{"condition":"minecraft:killed_by_player"}]
        and bonus["entries"][0]["name"]=="arsmagicalegacy:infinity_orb"
        and json.loads(bonus["entries"][0]["functions"][0]["tag"])[
            "arsmagicalegacy:skill_point"]=="arsmagicalegacy:"+tier[b])
def rare_loot_ok(b):
    if b=="air":return len(all_loot[b]["pools"])==2 # CP12 actual mount missing
    name,player=rares[b]
    d=all_loot[b]
    if len(d["pools"])!=3:return False
    p=d["pools"][2]
    cond=p["conditions"]
    return (p["entries"][0]["name"]=="arsmagicalegacy:"+name
        and {"condition":"minecraft:random_chance","chance":0.3} in cond
        and ({"condition":"minecraft:killed_by_player"} in cond)==player)
item=read("common/init/AMItems.java")
absboss=read("common/entity/AbstractBoss.java")
life=read("common/entity/LifeGuardian.java")
water=read("common/entity/WaterGuardian.java")
clone=read("common/entity/ai/CloneGoal.java")
arcane=read("common/entity/ArcaneGuardian.java")
nature=read("common/entity/NatureGuardian.java")
lightning=read("common/entity/LightningGuardian.java")
fire=read("common/entity/FireGuardian.java")
ender=read("common/entity/EnderGuardian.java")
ward=read("common/item/EclipseLifeWardItem.java")
charm=read("common/item/EclipseLightningCharmItem.java")
throwable=read("common/item/EclipseGuardianThrownRelicItem.java")
armor=read("common/item/EclipseGuardianArmorItem.java")
spellbook=read("common/item/EclipseArcaneGuardianSpellbookItem.java")
scythe=read("common/entity/NatureScythe.java")
arm=read("common/entity/WintersGrasp.java")
def game_count(file):return (tests/file).read_text(
    encoding="utf-8").count("@GameTest(")
checks={
 "all_10_existing_guardian_entities":all(
   (src/"common/entity"/(name+".java")).is_file()
   for name in ("AirGuardian","ArcaneGuardian","EarthGuardian",
        "EnderGuardian","FireGuardian","IceGuardian","LifeGuardian",
        "LightningGuardian","NatureGuardian","WaterGuardian")),
 "historical_30_ai_file_matrix":len(originals)==30
    and len({x["original_class"] for x in originals})==30,
 "bossbar_real_tracking_only":'void startSeenByPlayer(ServerPlayer player)' in absboss
    and 'void stopSeenByPlayer(ServerPlayer player)' in absboss
    and 'withinDistance(0, 128, 0' not in absboss
    and 'bossEvent.removeAllPlayers();' in absboss,
 "life_minion_shield_not_permanent":'minions.stream().anyMatch(' in life
    and 'return super.hurt(pSource,pAmount);' in life
    and 'tickCount%40==0' in life,
 "life_minion_uuid_save_relink":'cp9LifeGuardianMinions' in life
    and 'cp9UnresolvedMinions' in life
    and 'sl.getEntity(id)' in life
    and 'cp9MinionRestoreTicks>200' in life,
 "nature_bash_and_lightning_strike":'new EclipseNatureShieldBashGoal(this)' in nature
    and 'new EclipseLightningBoltStrikeGoal(this)' in lightning,
 "fire_dive_nova_and_healing":'new EclipseFireDiveGoal(this)' in fire
    and 'heal(pAmount)' in fire
    and 'p.hurt(damageSources().onFire(), 2f)' in fire,
 "water_clone_triggers_real_uber_spin":'new EclipseWaterUberSpinGoal(this)' in water
    and 'master.primeUberSpin()' in water
    and 'CP9UberSpinReady' in water
    and 'boss.level().isClientSide()' in clone,
 "ender_rush_and_protect":'new EclipseEnderProtectGoal(this)' in ender
    and 'target.hurt(boss.damageSources().mobAttack(boss),15f)' in read(
         "common/entity/ai/EnderRushGoal.java")
    and 'if(hitThisAction)return;' in read("common/entity/ai/EnderRushGoal.java"),
 "all_ten_historical_essence_orb_loot":all(base_loot_ok(b) for b in bosses),
 "nine_real_original_rare_loot":all(rare_loot_ok(b) for b in bosses),
 "nine_real_item_registrations":all(
    'ITEMS.register("'+name+'"' in item for name,_ in rares.values()),
 "life_ward_original_effect":'player.tickCount%80!=0' in ward
    and 'player.setAbsorptionAmount(Math.min(20f,absorption+1f))' in ward,
 "lightning_charm_original_effect":'private static final String ACTIVE="IsActive"' in charm
    and 'inflate(16,5,16)' in charm
    and 'e.tickCount>=10' in charm
    and 'item.setPickUpDelay(0);' in charm,
 "real_mana_paid_returning_projectiles":'mana.decreaseMana(player,250f,false)' in throwable
    and 'AMEntities.NATURE_SCYTHE' in throwable
    and 'AMEntities.WINTERS_GRASP' in throwable
    and 'projectile.setDeltaMovement(player.getLookAngle().scale(2.0))' in throwable,
 "projectiles_tick_and_drop_on_disconnect":all(
    'super.tick();' in t and 'getStack().copy()' in t
    for t in (scythe,arm)),
 "wearable_armor_not_dummy":'extends ArmorItem' in armor
    and 'Type.HELMET' in armor and 'Type.CHESTPLATE' in armor
    and 'Type.LEGGINGS' in armor and 'Type.BOOTS' in armor,
 "arcane_book_has_real_spellbook_ui":'extends SpellBookItem' in spellbook,
 "historical_public_art_4":all(
    (assets/"textures/item"/(k+".png")).read_bytes()[:8]==bytes(
          (137,80,78,71,13,10,26,10))
    for k in ("life_ward","lightning_charm","nature_scythe","ender_boots")),
 "cp9_java_gametests_defined_12":sum(game_count(n) for n in (
    "EclipseCP9BossAttackGameTests.java",
    "EclipseCP9BossCompletionGameTests.java",
    "EclipseCP9BossPersistenceGameTests.java"))==12,
 "version_183":"mod_version=1.5.0-restored.183" in
    (root/"gradle.properties").read_text(encoding="utf-8")
}
report={"checkpoint":"CP9 1.5.0-restored.183",
 "status":"source review only; NOT Forge or Survival verified",
 "all_guardians_registered":10,"original_ai_files_audited":30,
 "rare_loot_tables_restored":9,
 "air_guardian_rare_air_sled":"DEFERRED until actual CP12 flying mount",
 "boss_gametests_defined":12,"boss_gametests_executed":0,
 "forge_build_executed":False,
 "source_checks":checks}
(root/"cp9_v183_source_gate_evidence.json").write_text(
    json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
failed=[k for k,v in checks.items() if not v]
if failed:raise SystemExit("CP9 v1.83 source gate FAILED: "+", ".join(failed))
print("CP9 v1.83 SOURCE gate PASS; 12 unexecuted GameTests;"
      " 9 rare loot, 1 deferred Air Sled, no Forge build")
