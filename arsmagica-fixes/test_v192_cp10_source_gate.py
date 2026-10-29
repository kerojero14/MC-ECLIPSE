#!/usr/bin/env python3
"""CP10 v1.92 STATIC source evidence only. Does NOT compile Forge, execute
GameTests, render a skin, verify historical exact JAR semantics or produce
a playable jar. Sources: original Mithion EntityManager, 1.20.1 upstream.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v190_cp10_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
res=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated/data/arsmagicalegacy"
def read(path):return (src/path).read_text(encoding="utf-8")
entities=read("common/init/AMEntities.java")
items=read("common/init/AMItems.java")
event=read("common/handler/EventHandler.java")
client=read("client/ClientInit.java")
hecate=read("common/entity/EclipseHecate.java")
darkling=read("common/entity/EclipseDarkling.java")
elemental=read("common/entity/EclipseOriginalElemental.java")
rift=read("common/entity/EclipseRiftStorage.java")
spell=read("common/spell/component/Rift.java")
ids=("hecate","darkling","earth_elemental","fire_elemental",
     "water_elemental","mana_elemental","rift_storage")
rtypes=("HECATE","DARKLING","EARTH_ELEMENTAL","FIRE_ELEMENTAL",
        "WATER_ELEMENTAL","MANA_ELEMENTAL","RIFT_STORAGE")
mobids=ids[:6]
def loot_ok(id):
    d=json.loads((generated/"loot_tables/entities"/(id+".json")).read_text(
        encoding="utf-8"))
    return d["type"]=="minecraft:entity" and "pools" in d
def biome_mods():
    directory=generated/"forge/biome_modifier"
    return {p.name:json.loads(p.read_text(encoding="utf-8"))
            for p in directory.glob("cp10_*.json")}
biomes=biome_mods()
checks={
 "seven_real_unique_registry_ids":all(
     entities.count('ENTITY_TYPES.register("'+id+'"')==1 for id in ids),
 "hecate_zombie_actual_hard_invisibility_and_sun":
     "extends Zombie" in hecate and "Difficulty.HARD" in hecate
     and "MobEffects.INVISIBILITY,60,2" in hecate
     and 'tag.putInt("cp10InvisibilityCooldown"' in hecate
     and "hurt(damageSources().onFire(),4f)" in hecate,
 "darkling_real_leap_and_synced_angry":
     "extends Monster" in darkling and "LeapAtTargetGoal(this,0.6f)" in darkling
     and "entityData.set(ANGRY,getTarget()!=null" in darkling,
 "four_distinct_elemental_entity_java_files":all(
    (src/"common/entity"/("Eclipse"+k+"Elemental.java")).is_file()
    for k in ("Earth","Fire","Water","Mana")),
 "fire_no_building_grief_and_20tick_bolt":
     "new NoGriefFirebolt(server,this" in elemental
     and "protected void onHitBlock(BlockHitResult blockHit)" in elemental
     and "if(server.addFreshEntity(bolt))rangedCooldown=20;" in elemental,
 "water_real_knockback_and_clearly_temporary_slow":
     "kind==Kind.WATER" in elemental
     and "target.push(v.x,.55,v.z)" in elemental
     and "MobEffects.MOVEMENT_SLOWDOWN,100,1" in elemental,
 "water_actual_aquatic_breathing_and_swimming":
     "return kind==Kind.WATER;" in elemental
     and "new RandomSwimmingGoal(this,.55d,20)" in elemental
     and "else\n            goalSelector.addGoal(6,new WaterAvoidingRandomStrollGoal" in elemental,
 "mana_real_spell_resource_draining_and_miss":
     "random.nextInt(100)<43" in elemental
     and "mana.decreaseMana(player,drain,false)" in elemental
     and "player.hurt(damageSources().magic(),1f)" in elemental,
 "six_original_public_mob_pngs":all(
     (res/"textures/entity"/(id+".png")).read_bytes()[:8]
        ==bytes((137,80,78,71,13,10,26,10)) for id in mobids),
 "seven_client_renderers":all(
     "event.registerEntityRenderer(AMEntities."+key+".get()" in client
     for key in rtypes),
 "six_registered_spawn_eggs":all(
     'ITEMS.register("'+id+'_spawn_egg"' in items for id in mobids),
 "six_real_generated_spawn_egg_models":all(
     json.loads((generated.parent.parent/"assets/arsmagicalegacy/models/item"/
           (id+"_spawn_egg.json")).read_text(encoding="utf-8"))["parent"]
       =="minecraft:item/template_spawn_egg" for id in mobids),
 "attributes_and_spawn_validation":all(
     "event.put(AMEntities."+key+".get()" in event
     for key in rtypes)
     and all("evt.register(AMEntities."+key+".get()" in event
       for key in rtypes[:6]),
 "eight_valid_forge_biome_modifiers":
     len(biomes)==8 and all(d["type"]=="forge:add_spawns"
        and d["spawners"]["weight"]>0
        and d["spawners"]["minCount"]>=1
        and d["spawners"]["maxCount"]>=d["spawners"]["minCount"]
        for d in biomes.values()),
 "no_darkling_outside_nether":
     biomes["cp10_darkling_nether.json"]["biomes"]=="#minecraft:is_nether",
 "six_historical_creature_loot_tables":
     all(loot_ok(id) for id in mobids)
     and "arsmagicalegacy:mana_cake" in
       (generated/"loot_tables/entities/mana_elemental.json").read_text(
        encoding="utf-8"),
 "rift_world_ttl_and_storage_delegation":
     "extends PathfinderMob" in rift
     and "entityData.define(LIFETIME,1200);" in rift
     and "entityData.define(ROWS,1);" in rift
     and "RiftMenu.rift(window,inv,sp,rows)" in rift
     and "MAX_RIFT_SIZE" in rift
     and "tag.putInt(\"cp10RiftAge\",age)" in rift,
 "rift_spell_block_actually_spawns_world_entity":
     "AMEntities.RIFT_STORAGE.get().create(server)" in spell
     and "server.addFreshEntity(rift)" in spell
     and "server.noCollision(rift,rift.getBoundingBox())" in spell,
 "existing_summons_not_doubled":
     __import__("re").findall(r'ENTITY_TYPES\.register\(\s*"battle_chicken"',entities).__len__()==1
     and __import__("re").findall(r'ENTITY_TYPES\.register\(\s*"hell_cow"',entities).__len__()==1,
 "cp10_gametests_defined_six":
     (root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP10CreatureGameTests.java"
      ).read_text(encoding="utf-8").count("@GameTest(")==6,
 "checkpoint_version_190":
     "mod_version=1.5.0-restored.192" in
     (root/"gradle.properties").read_text(encoding="utf-8")
}
report={
 "checkpoint":"CP10 first restoration pass v1.92",
 "original_reference":"Mithion/ArsMagica2 public sources; specific 1.10.2 JAR not reread",
 "state":"SOURCE ONLY: unbuilt, no actual GameTests, no gameplay certification",
 "new_mob_types":6, "new_visual_rift_entity":1,
 "existing_special_summons_preserved":2,
 "original_public_texture_pngs":6,
 "forge_biome_modifiers":len(biomes),
 "cp10_java_gametests_defined":6,
 "cp10_java_gametests_executed":0,
 "forge_build_performed":False,
 "checks":checks
}
(root/"cp10_v192_source_evidence.json").write_text(
     json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
bad=[k for k,v in checks.items() if not v]
if bad:raise SystemExit("CP10 v1.92 static source gate FAILED: "+", ".join(bad))
print("CP10 v1.92 SOURCE gate passes (if actually run); six GameTests defined, ZERO executed, no Forge build.")
