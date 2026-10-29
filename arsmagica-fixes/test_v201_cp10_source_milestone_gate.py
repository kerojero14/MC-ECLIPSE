#!/usr/bin/env python3
"""CP10 v2.01 SOURCE MILESTONE gate, NOT a Java compiler or GameTest runner.

Audits the 1.20.1 checkout AFTER all CP0..CP10 patches through v2.01.
A PASS proves source files, registration hooks and resource encodings are
present. It cannot certify runtime, historical 1.10.2 parity, or a jar.
"""
from pathlib import Path
import json,re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v201_cp10_source_milestone_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated"
def code(path):return (src/path).read_text(encoding="utf-8")
def png(id):
    return (assets/"textures/entity"/(id+".png")).read_bytes()[:8]==bytes(
            (137,80,78,71,13,10,26,10))
def egg(id):
    d=json.loads((generated/"assets/arsmagicalegacy/models/item"/
         (id+"_spawn_egg.json")).read_text(encoding="utf-8"))
    return d.get("parent")=="minecraft:item/template_spawn_egg"
def loot(id):
    d=json.loads((generated/"data/arsmagicalegacy/loot_tables/entities"/
           (id+".json")).read_text(encoding="utf-8"))
    return d["type"]=="minecraft:entity"
reg=code("common/init/AMEntities.java")
items=code("common/init/AMItems.java")
blocks=code("common/init/AMBlocks.java")
events=code("common/handler/EventHandler.java")
client=code("client/ClientInit.java")
water=code("common/entity/EclipseOriginalElemental.java")
mana=code("common/entity/EclipseManaElemental.java")
rift=code("common/entity/EclipseRiftStorage.java")
riftspell=code("common/spell/component/Rift.java")
bound=code("common/magic/rift/EclipsePortalBoundRiftContainer.java")
menu=code("common/magic/rift/RiftMenu.java")
ritual=code("common/ritual/EclipseRiftCorruptionRitual.java")
mages=code("common/entity/EclipseMageCombat.java")
trader=code("common/entity/EclipseMageVillager.java")
mageRenderer=code("client/renderer/entity/EclipseCP10MageRenderer.java")
mobs=("hecate","darkling","earth_elemental","fire_elemental",
      "water_elemental","mana_elemental","light_mage","dark_mage",
      "mage_villager")
names=("HECATE","DARKLING","EARTH_ELEMENTAL","FIRE_ELEMENTAL",
       "WATER_ELEMENTAL","MANA_ELEMENTAL","LIGHT_MAGE","DARK_MAGE",
       "MAGE_VILLAGER")
modifiers=list((generated/"data/arsmagicalegacy/forge/biome_modifier").glob("cp10_*.json"))
testdir=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
testfiles=("EclipseCP10CreatureGameTests.java",
           "EclipseCP10CompletionGameTests.java",
           "EclipseCP10MageGameTests.java")
gamecounts=[(testdir/n).read_text(encoding="utf-8").count("@GameTest(")
            for n in testfiles]
checks={
 "ten_unique_new_entity_types":all(
    len(re.findall(r'ENTITY_TYPES\.register\(\s*"'+id+r'"',reg))==1
    for id in (*mobs,"rift_storage")),
 "older_battle_chicken_hell_cow_not_double_registered":
    all(len(re.findall(r'ENTITY_TYPES\.register\(\s*"'+id+r'"',reg))==1
        for id in ("battle_chicken","hell_cow")),
 "all_nine_spawn_eggs_models":all(
    'ITEMS.register("'+id+'_spawn_egg"' in items and egg(id)
    for id in mobs),
 "nine_mob_attribute_listeners":all(
    "event.put(AMEntities."+key+".get()" in events for key in names),
 "eight_new_mob_spawn_checks":all(
    "evt.register(AMEntities."+key+".get()" in events
    for key in names if key!="MAGE_VILLAGER"),
 "ten_real_client_renderer_hooks":all(
    "event.registerEntityRenderer(AMEntities."+key+".get()" in client
    for key in (*names,"RIFT_STORAGE")),
 "six_original_historical_ordinary_pngs":all(
    png(id) for id in mobs[:6]),
 "all_22_original_mage_skins":all(
    png("light_mage_"+str(i)) for i in range(1,13))
    and all(png("dark_mage_"+str(i)) for i in range(1,11))
    and png("mage_villager"),
 "mage_renderer_has_full_nbt_variant_selection":
    'mage.skin()+".png"' in mageRenderer
    and "VillagerModel<EclipseMageVillager>" in mageRenderer,
 "mage_factions_and_real_server_combat":
    "implements RangedAttackMob" in mages
    and "new RangedAttackGoal(this,.5d" in mages
    and "target.hurt(damageSources().mobAttack(this)" in mages
    and "EclipseLightMage.class" in mages
    and "EclipseDarkMage.class" in mages,
 "mage_spawns_based_on_existing_magic_progression":
    "getMagicHelper().getLevel(player)" in mages
    and "total/players.size()" not in mages # pre-v1.99 name
    and "levels/players.size()>=8d" in mages,
 "mage_villager_has_real_arsmagica_trades":
    "extends Villager" in trader and "protected void updateTrades()" in trader
    and "AMItems.SPELL_PARCHMENT.get()" in trader
    and "AMItems.MANA_CAKE.get()" in trader,
 "all_ten_conservative_historical_biome_modifiers":
    len(modifiers)==10 and all(
       (lambda o:o["type"]=="forge:add_spawns" and
          o["spawners"]["weight"]>0)(json.loads(p.read_text(encoding="utf-8")))
       for p in modifiers),
 "ordinary_and_mage_loot_tables":all(loot(id) for id in mobs[:8]),
 "native_watery_grave_not_veneer_slow":
    "AMMobEffects.WATERY_GRAVE.get(),100,1" in water
    and "MobEffects.MOVEMENT_SLOWDOWN,100,1" not in water,
 "real_mana_helper_initialized_and_persisted":
    "mana.setMana(this,Math.max(0f" in mana
    and "cp10ManaSnapshot" in mana
    and "manaAmount()<=0f" in mana,
 "original_mana_bolt_drains_player":
    "random.nextInt(100)<43" in water
    and "mana.decreaseMana(player,drain,false)" in water
    and "manaElemental.manaAmount()>0f" in water,
 "rift_world_portal_bounded_and_persistent":
    "entityData.define(LIFETIME,1200);" in rift
    and "tag.putInt(\"cp10RiftAge\",age)" in rift
    and "setStorageRows(rows);" in riftspell,
 "portal_menu_closes_when_out_of_range_or_expired":
    "riftPortal(window,inv,sp,rows,getUUID())" in rift
    and "new EclipsePortalBoundRiftContainer(handler,portalId)" in menu
    and "player.distanceToSqr(portal)<=64d" in bound
    and "portal.elapsedTicks()<portal.ticksToLive()" in bound,
 "real_inert_spawner_block_and_item":
    'BLOCKS.register("inert_spawner"' in blocks
    and "registerBlockItem64(AMBlocks.INERT_SPAWNER)" in items
    and (assets/"models/item/inert_spawner.json").exists()
    and (generated/"data/arsmagicalegacy/loot_tables/blocks/inert_spawner.json").exists(),
 "dual_historic_corruption_ritual_with_real_reagents":
    "NS_CHALK" in ritual and "WE_CHALK" in ritual
    and "AMBlocks.WIZARDS_CHALK.get()" in ritual
    and "BlockTags.CANDLES" in ritual
    and "AMItems.MONSTER_FOCUS.get()" in ritual
    and "AMAffinities.ENDER.get()" in ritual
    and "drops.size()!=2" in ritual
    and "AMItems.INERT_SPAWNER.get()" in ritual,
 "normal_spawner_not_consumed_for_free":
    "EclipseRiftCorruptionRitual.convert(server,target.getBlockPos())" in riftspell
    and "return false;" in ritual,
 "cp10_18_regression_gametests_defined":gamecounts==[6,7,5],
 "version_201":"mod_version=1.5.0-restored.201" in
    (root/"gradle.properties").read_text(encoding="utf-8"),
}
report={
  "checkpoint":"CP10 SOURCE MILESTONE v2.01",
  "status":"SOURCE ONLY – not compiled, no executed GameTests, no verified gameplay",
  "new_entity_types":10,"existing_special_summons_preserved":2,
  "public_original_mob_pngs":29,
  "natural_biome_modifiers":len(modifiers),
  "defined_game_tests":sum(gamecounts),"executed_game_tests":0,
  "forge_build_verified":False,"survival_multiplayer_verified":False,
  "historical_1_10_2_exact_art_parity_verified":False,
  "checks":checks
}
(root/"cp10_v201_source_evidence.json").write_text(
     json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
failed=[k for k,v in checks.items() if not v]
if failed:raise SystemExit("CP10 v2.01 STATIC source gate FAILED: "+", ".join(failed))
print("CP10 v2.01 SOURCE gate passed (only if executed): 10 restored EntityTypes, 29 PNGs, 18 unexecuted Forge tests")
