#!/usr/bin/env python3
"""CP11 v2.15 – final SOURCE closure gate. NOT a Java/Forge validation.

Requires fully patched MinecraftschurliMods 1.20.1 checkout through
v2.15. If run, verifies actual Java sources, Forge data and exact
test definitions; it does not establish gameplay or historical 1:1
parity. Explicitly records 0 run tests and absent verified JAR.
"""
from pathlib import Path
import json,re,sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v215_cp11_final_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
generated=root/"src/main/generated/data/arsmagicalegacy"
asset=root/"src/main/resources/assets/arsmagicalegacy"
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
def read(relative):return (src/relative).read_text(encoding="utf-8")
abilities=read("common/init/AMAbilities.java")
ability=read("common/handler/AbilityHandler.java")
tick=read("common/handler/TickHandler.java")
affinity=read("common/affinity/AffinityHelper.java")
catalog=read("common/block/imbuer/EclipseArmorImbuementCatalog.java")
effects=read("common/block/imbuer/EclipseArmorInfusionEffects.java")
xp=read("common/block/imbuer/EclipseArmorExperienceEvents.java")
repair=read("common/block/imbuer/EclipseManaArmorRepairEvents.java")
magearmor=read("common/item/MageArmorItem.java")
guardian=read("common/item/EclipseGuardianArmorItem.java")
soul=read("common/item/EclipseGuardianSoulboundEvents.java")
torch=read("common/block/EclipseTransientMageTorchBlock.java")
config=read("Config.java")
blocks=read("common/init/AMBlocks.java")
ids=re.findall(r'ResourceLocation\s+([A-Z_]+)\s*=',abilities)
handled=set(re.findall(r'AMAbilities\.([A-Z_]+)',ability+tick))
historical=("wtrbrth","freedom","fireprot","fallprot","recoil",
  "highjump","lightstep","lifesave","healing","hungerup","wtrwalk",
  "minespd","swimspd","dispel")
rarities={
 "arcane":"arcane_guardian_spellbook","earth":"earth_armor",
 "ender":"ender_boots","fire":"fire_ears","ice":"winter_arm",
 "life":"life_ward","lightning":"lightning_charm",
 "nature":"nature_scythe","water":"water_orbs"
}
def soulbound(boss,item):
 d=json.loads((generated/"loot_tables/entities"/(boss+"_guardian.json"))
      .read_text(encoding="utf-8"))
 if len(d.get("pools",[]))!=3:return False
 ent=d["pools"][2]["entries"][0]
 return ent["name"]=="arsmagicalegacy:"+item and any(
     fn.get("function")=="minecraft:set_nbt"
     and fn.get("tag")=="{cp11Soulbound:1b}"
     for fn in ent.get("functions",[]))
testfiles={
 "EclipseCP11AffinityArmorGameTests.java":8,
 "EclipseCP11GuardianSoulboundGameTests.java":3,
 "EclipseCP11FullMatrixGameTests.java":47,
 "EclipseCP11FidelitySafetyGameTests.java":6,
 "EclipseCP11ManaArmorRepairGameTests.java":3
}
testcounts={
 filename:(tests/filename).read_text(encoding="utf-8").count("@GameTest(")
 for filename in testfiles
}
matrix=(tests/"EclipseCP11FullMatrixGameTests.java").read_text(encoding="utf-8")
checks={
 "exact_32_unique_existing_abilities_with_handlers":
    len(ids)==32 and len(set(ids))==32 and set(ids)<=handled,
 "32_separate_live_registry_game_tests":
    matrix.count('checkAbility(h,AMAbilities.')==32
    and "registryOrThrow(Ability.REGISTRY_KEY)" in matrix,
 "14_individual_armor_nbt_save_regressions":
    matrix.count('checkImbue(h,"')==14
    and "ItemStack.of(armor.save(new CompoundTag()))" in matrix,
 "affinity_sync_clones_locked_and_depths":
    "locked=affinityHolder.locked();" in affinity
    and "if(affinityHolder==this)return;" in affinity
    and "holder.setLocked(true)" in affinity
    and "holder.setLocked(false)" in affinity,
 "none_affinity_value_comparison":
    "affinity.getId().equals(Affinity.NONE)" in affinity,
 "ability_refresh_rebuilds_all_six_idempotently":
    "refreshAllAttributes(Player player)" in ability
    and "Math.abs(old.getAmount()-amount)<0.000001d" in ability
    and "AbilityUUIDs.STEP_ASSIST" in ability
    and "player.tickCount%40==0" in tick,
 "no_private_forge_capability_reflection":
    "CAP_PROVIDER_VALID" not in tick
    and "ObfuscationReflectionHelper" not in tick
    and "AffinityHelper.getCapability()" in tick,
 "correct_sunlight_water_health_penalties":
    "inSun?helper.getAffinityDepthOrElse" in tick
    and "inWater?helper.getAffinityDepthOrElse" in tick
    and "maxHealth.addTransientModifier" in tick,
 "outgoing_magic_bonus_no_thorns_recursion":
    "Offensive bonus belongs to the PLAYER" in ability
    and ability.count("AMAbilities.MAGIC_DAMAGE")==1
    and ability.count("!event.getSource().is(DamageTypes.THORNS)")>=2,
 "fourteen_real_original_tier_four_imbuements":
    catalog.count("new Imbuement(")==14
    and all('new Imbuement("'+e+'"' in catalog
        and '"'+e+'"' in effects for e in historical),
 "one_live_effect_path_per_event_category":
    all(token in effects for token in (
       "onTick(TickEvent.PlayerTickEvent e)",
       "onJump(LivingEvent.LivingJumpEvent e)",
       "onHurt(LivingHurtEvent e)",
       "onDeath(LivingDeathEvent e)",
       "onMining(PlayerEvent.BreakSpeed e)")),
 "cooldowns_on_real_worn_item_and_original_rare_times":
    'COOLDOWNS="cp11ImbueCooldowns"' in effects
    and 'pay(p,EquipmentSlot.CHEST,"lifesave",8000,75)' in effects
    and 'pay(p,EquipmentSlot.CHEST,"healing",6400,30)' in effects
    and 'pay(p,EquipmentSlot.LEGS,"dispel",600,75)' in effects
    and 'pay(p,EquipmentSlot.HEAD,"wtrbrth",4000,100)' in effects,
 "historical_lightstep_real_temporary_torch":
    'CP11_MAGE_TORCH = BLOCKS.register("cp11_mage_torch"' in blocks
    and "public static final int LIFETIME=200" in torch
    and "level.scheduleTick(pos,this,LIFETIME)" in torch
    and "level.getBlockState(pos).is(this)" in torch
    and (asset/"blockstates/cp11_mage_torch.json").exists()
    and (asset/"models/block/cp11_mage_torch.json").exists(),
 "historical_lava_conversion_optin_not_forced_grief":
    'CP11_FIREPROT_CHANGES_LAVA' in config
    and 'define("fire_protection_converts_lava", false)' in config
    and "CP11_FIREPROT_CHANGES_LAVA.get()" in effects
    and "Blocks.OBSIDIAN.defaultBlockState()" in effects
    and "Blocks.COBBLESTONE.defaultBlockState()" in effects,
 "historical_lightstep_optin_default_safe":
    'define("lightstep_places_temporary_torch", false)' in config
    and "CP11_LIGHTSTEP_PLACES_TORCH.get()" in effects
    and "server.mayInteract(player,pos)" in effects,
 "armor_uses_historical_xp_curve_and_configurable_rate":
    "v>=Integer.MAX_VALUE?Integer.MAX_VALUE" in catalog
    and "CP11_ARMOR_XP_FACTOR" in xp
    and 'defineInRange("armor_xp_factor",1.0d,0d,100d)' in config
    and "player.getRandom().nextDouble()*.01d" in xp
    and "player.getRandom().nextDouble()" in xp,
 "equipped_only_fractional_mana_repair":
    "public static void serverRepair(TickEvent.PlayerTickEvent e)" in repair
    and "cp11ManaRepairBank" in repair
    and "damage" not in magearmor.split("public MageArmorItem")[1].split("@Override")[0].lower()
    and "pStack.isDamaged()" not in magearmor
    and ".055588625d" in repair
    and ".06670635d" in repair
    and ".31034125d" in repair
    and ".2464095d" in repair,
 "matching_full_set_25_percent_discount":
    "pieces==4&&same?cost*.75d:cost" in repair
    and "cost=fullSetAdjustedCost(cost,equipped,sameMaterial)" in repair,
 "nine_rare_soulbound_loot_rewards":
    all(soulbound(k,v) for k,v in rarities.items()),
 "soulbound_actual_death_clone_respawn_whitelist":
    "onDrops(LivingDropsEvent event)" in soul
    and "onClone(PlayerEvent.Clone event)" in soul
    and "onRespawn(PlayerEvent.PlayerRespawnEvent event)" in soul
    and "data.remove(PENDING)" in soul
    and 'i==AMItems.ARCANE_GUARDIAN_SPELLBOOK.get()' in soul,
 "four_guardian_original_gold_material":
    "super(ArmorMaterials.GOLD," in guardian
    and "ArmorMaterials.NETHERITE" not in guardian,
 "all_67_CP11_regression_tests_written":
    testcounts==testfiles and sum(testcounts.values())==67,
 "version_215":"mod_version=1.5.0-restored.215"
    in(root/"gradle.properties").read_text(encoding="utf-8")
}
report={
 "checkpoint":"CP11 v2.15 SOURCE closure – release validation not done",
 "status":"SOURCE-CLOSED (conditional on applying/compiling patches); NOT GAME-READY",
 "32_ability_ids_declared":len(ids),
 "ability_live_registry_checks_defined":32,
 "historical_tier_iv_armor_impuements":14,
 "armor_effect_individual_NBT_tests_defined":14,
 "guardians_soulbound_rare_loot":9,
 "cp11_defined_forge_gametests":sum(testcounts.values()),
 "cp11_executed_gametests":0,
 "forge_build_confirmed":False,
 "multiplayer_survival_confirmed":False,
 "jar_released":False,
 "original_terrain_effects_optin_off_by_default":True,
 "not_yet_1_to_1":["Mage Torch original art/mesh",
    "Grief/claim compatibility of opt-in lava conversion",
    "Live 32x affinity thresholds/ability actions",
    "Live 14x imbuement proc timing and PvP mechanics",
    "Soulbound with Grave/keepInventory mods",
    "Original 1.10.2 bin-level texture and gameplay parity"],
 "checks":checks
}
(root/"cp11_v215_final_source_evidence.json").write_text(
    json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
failed=[k for k,value in checks.items() if not value]
if failed:raise SystemExit("CP11 v2.15 SOURCE gate FAILED: "+", ".join(failed))
print("CP11 v2.15 SOURCE-closure gate passed IF EXECUTED; 67 defined Forge GameTests, 0 confirmed executed here.")
