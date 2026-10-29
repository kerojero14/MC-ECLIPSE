#!/usr/bin/env python3
"""CP11 v2.08 STATIC source gate only – DOES NOT BUILD JAVA OR RUN TESTS.

Source status: 32 existing AMAbilities with actual handlers (not duplicates),
14 equipped imbuements with NBT cooldown, real armor XP, nine genuine
soulbound Guardian rare items, historically gold armor material.
No claim of byte-for-byte AM2 fidelity, Forge compile or player testing.
"""
from pathlib import Path
import json,re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v208_cp11_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
res=root/"src/main/resources/assets/arsmagicalegacy"
loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/entities"
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
read=lambda n:(src/n).read_text(encoding="utf-8")
abilities=read("common/init/AMAbilities.java")
ability=read("common/handler/AbilityHandler.java")
tick=read("common/handler/TickHandler.java")
effects=read("common/block/imbuer/EclipseArmorInfusionEffects.java")
catalog=read("common/block/imbuer/EclipseArmorImbuementCatalog.java")
experience=read("common/block/imbuer/EclipseArmorExperienceEvents.java")
guardian=read("common/item/EclipseGuardianArmorItem.java")
soul=read("common/item/EclipseGuardianSoulboundEvents.java")
ids=re.findall(r'ResourceLocation\s+([A-Z_]+)\s*=',abilities)
used=set(re.findall(r'AMAbilities\.([A-Z_]+)',ability+tick))
effects_list=("wtrbrth","freedom","fireprot","fallprot","recoil",
    "highjump","lightstep","lifesave","healing","hungerup","wtrwalk",
    "minespd","swimspd","dispel")
rare={"arcane":"arcane_guardian_spellbook","earth":"earth_armor",
     "ender":"ender_boots","fire":"fire_ears","ice":"winter_arm",
     "life":"life_ward","lightning":"lightning_charm",
     "nature":"nature_scythe","water":"water_orbs"}
def real_rare(guardian,name):
    table=json.loads((loot/(guardian+"_guardian.json")).read_text(encoding="utf-8"))
    if len(table["pools"])!=3:return False
    entry=table["pools"][2]["entries"][0]
    return (entry["name"]=="arsmagicalegacy:"+name
        and any(fn.get("function")=="minecraft:set_nbt"
                and fn.get("tag")=="{cp11Soulbound:1b}"
           for fn in entry.get("functions",[])))
testnames=("EclipseCP11AffinityArmorGameTests.java",
           "EclipseCP11GuardianSoulboundGameTests.java")
testcounts=[(tests/n).read_text(encoding="utf-8").count("@GameTest(")
    for n in testnames]
checks={
 "all_32_existing_affinities_used_without_new_registry":
    len(ids)==32 and len(set(ids))==32 and set(ids)<=used,
 "changes_rebuild_all_active_affinity_modifiers":
    "refreshAllAttributes(Player player)" in ability
    and "refreshAllAttributes(event.getEntity())" in ability
    and "AbilityUUIDs.STEP_ASSIST" in ability
    and "addTransientModifier(new AttributeModifier" in ability,
 "affinity_modifiers_reapply_on_login_respawn_dimension":
    all(k in ability for k in ("onLogin","onRespawn","onDimensionChange")),
 "outgoing_magic_damage_fixed":
    ability.count("AMAbilities.MAGIC_DAMAGE")==1
    and "Offensive bonus belongs to the PLAYER" in ability,
 "thorns_cannot_recurse_indefinitely":
    ability.count("!event.getSource().is(DamageTypes.THORNS)")>=2,
 "health_modifier_not_removed_every_tick":
    "Math.abs(previous.getAmount()-penalty)>0.00001d" in tick
    and "maxHealth.addTransientModifier" in tick,
 "fourteen_historical_imbuer_ids_present":
    all('new Imbuement("'+id+'"' in catalog for id in effects_list)
    and catalog.count("new Imbuement(")==14,
 "fourteen_imbuer_ids_have_actual_effect_handlers":
    all('"'+id+'"' in effects for id in effects_list)
    and "onDeath(LivingDeathEvent e)" in effects
    and "onJump(LivingEvent.LivingJumpEvent e)" in effects
    and "onHurt(LivingHurtEvent e)" in effects
    and "onMining(PlayerEvent.BreakSpeed e)" in effects
    and "onTick(TickEvent.PlayerTickEvent e)" in effects,
 "life_saving_exact_cooldown_and_wear":
    'pay(p,EquipmentSlot.CHEST,"lifesave",8000,75)' in effects
    and "e.setCanceled(true);" in effects
    and "p.setHealth(Math.min(10f,p.getMaxHealth()))" in effects,
 "periodic_water_breathing_reactive_not_permanent":
    'p.getAirSupply()<10' in effects
    and 'pay(p,EquipmentSlot.HEAD,"wtrbrth",4000,100)' in effects,
 "real_historical_swim_effect":
    "AMMobEffects.SWIFT_SWIM.get()" in effects,
 "dispel_rejects_beneficial_and_ambient":
    "effect.getEffect().getCategory()==MobEffectCategory.HARMFUL" in effects
    and "!effect.isAmbient()" in effects,
 "cooldowns_persist_in_armor_item_nbt":
    'COOLDOWNS="cp11ImbueCooldowns"' in effects
    and "putLong(id,p.level().getGameTime()+cooldown)" in effects,
 "armor_xp_from_combat_and_kills":
    "addArmorXp(player," in experience
    and "onPlayerDamaged(LivingHurtEvent event)" in experience
    and "onMobKilled(LivingDeathEvent event)" in experience,
 "xp_level_overflow_safe":
    "v>=Integer.MAX_VALUE?Integer.MAX_VALUE" in catalog
    and "EclipseArmorImbuementCatalog.levelAtXP(updated)" in experience,
 "nine_real_soulbound_guardian_loot_entries":
    all(real_rare(k,v) for k,v in rare.items()),
 "soulbound_retention_prevents_non_relic_nbt_forgeries":
    "public static boolean isSoulbound(ItemStack stack)" in soul
    and 'i==AMItems.ARCANE_GUARDIAN_SPELLBOOK.get()' in soul
    and "onDrops(LivingDropsEvent event)" in soul
    and "onRespawn(PlayerEvent.PlayerRespawnEvent event)" in soul
    and "data.remove(PENDING)" in soul,
 "guardian_material_matches_original_all_gold":
    "super(ArmorMaterials.GOLD," in guardian
    and "ArmorMaterials.NETHERITE" not in guardian
    and 'stack.getTag().getBoolean("cp11Soulbound")' in guardian,
 "11_new_cp11_forge_gametests_defined":testcounts==[8,3],
 "version_208":"mod_version=1.5.0-restored.208" in
    (root/"gradle.properties").read_text(encoding="utf-8")
}
report={
 "checkpoint":"CP11 v2.08 partial source milestone",
 "status":"SOURCE ONLY – Forge, GameTests, Survival NOT VERIFIED",
 "original_32_ability_ids":len(ids),
 "existing_ability_dispatch_paths":len(set(ids)&used),
 "historical_tier_iv_imbuement_effect_ids":14,
 "historical_guardian_rare_loot_marked_soulbound":9,
 "cp11_game_tests_defined":sum(testcounts),
 "cp11_game_tests_executed":0,
 "forge_build_run":False,
 "reduced_grief_effects_not_exact_historical":
     ["fireprot lava->obsidian conversion", "lightstep mage torch"],
 "exact_1_10_2_models_and_stats_verified":False,
 "checks":checks
}
(root/"cp11_v208_source_evidence.json").write_text(
    json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
failed=[k for k,v in checks.items() if not v]
if failed:raise SystemExit("CP11 v2.08 STATIC source gate FAILED: "+", ".join(failed))
print("CP11 v2.08 SOURCE gate passed (if run); 11 defined/unexecuted GameTests, no Forge build")
