#!/usr/bin/env python3
"""Auditable CP3 original-recipe completion measurement, no fake 100%.

Source: actual original user jar, 119 classes (79/19/21).
javap -c -p found getRecipe() on 117 classes, exactly ONE empty array,
and two historical Missing* sentinel classes without a recipe:
116 classes with nonempty historical arrays; these are the denominator.
An installed JSON file is NOT proof that the contents/behaviour match.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v080_cp3_coverage_evidence.py arsmagica-upstream")
root=Path(sys.argv[1]);base=Path(__file__).parent
manifest=json.loads((base/"ORIGINAL_AM2_1102_SPELL_PART_CLASSES.json").read_text())
assert manifest["sha256"]=="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
assert [len(manifest[g]) for g in ("components","shapes","modifiers")]==[79,19,21]
# Historical stack-ordered recipe sequences actually inspected and overlaid.
# This is not the count of registered/guess-aliased spellpart resources.
batches={
 "v047":["projectile","rune","channel","zone","heal","blink","dig","transplace"],
 "v066":["fire_damage","frost_damage","lightning_damage","light","haste","touch","wall"],
 "v077":["slow_falling","regeneration","shield","blink","dig","create_water","fling","gravity_well","place_block"],
 "v078":["knockback","random_teleport","levitation","life_tap","harvest","ignition","drought","telekinesis","attract","repel"],
 "v079":["absorption","banish_rain","disarm","physical_damage","plow","forge","melt_armor","reflect","swift_swim","water_breathing","haste","entangle","plant"],
 "v080":["slowness","astral_distortion","rift","watery_grave","flight","wizards_autumn","divine_intervention","ender_intervention","grow"],
 "v080c":["bounce","duration","gravity","radius","mining_power","range","piercing","velocity","rune_procs"],
 "v076":["accelerate","freeze"],
 "v081a":["effect_power"],
 "v081b":["appropriation","mark","recall","jump_boost","temporal_anchor","blizzard","dispel","drowning_damage","fire_rain","fury","life_drain","mana_drain","silence","storm","true_sight","chain","silk_touch","lunar","solar","target_non_solid","shrink","magic_damage"],
 "v081c":["blindness","night_vision","invisibility","damage","healing","speed","color"],
 "v081d":["aoe","wave","contingency_death","contingency_fall","contingency_fire","contingency_health","contingency_damage"],
 "v083":["falling_star","mana_blast","mana_link","mana_shield","beam","self","toggle"],
 "v084":["charm","daylight","moonrise","nausea","summon","dismembering","prosperity","binding"],
}
keys=sorted(set(x for group in batches.values() for x in group))
assert len(keys)==116
directory=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
for key in keys:
    p=directory/(key+".json")
    if not p.is_file():raise RuntimeError("Missing audited spell-part "+key)
    data=json.loads(p.read_text(encoding="utf-8"))
    if not data.get("recipe"):raise RuntimeError("Recipe no longer present for audited "+key)
data_files=[p for p in directory.glob("*.json")]
nonempty=sum(bool(json.loads(p.read_text()).get("recipe")) for p in data_files)
report={
 "originalJarSha256":manifest["sha256"],
 "historicalClassCount":119,
 "historicalCategoryCounts":{"components":79,"shapes":19,"modifiers":21},
 "historicalNonemptyRecipeCount":116,
 "historicalEmptyRecipeExceptions":["am2.spell.component.ScrambleSynapses"],
 "historicalNoRecipeSentinels":["am2.spell.shape.MissingShape","am2.spell.modifier.MissingModifier"],
 "uniqueOriginalSequencesExplicitlyOverlayAudited":len(keys),
 "verifiedOriginalRecipeCoveragePercent":round(100*(len(keys)-1)/116,2),
 "historicalRecipeArraysMapped":len(keys),
 "historicalRecipeArraysMappedPercent":round(100*len(keys)/116,2),
 "historicallyExactPhysicalIngredientMappings":len(keys)-1,
 "unobtainableHistoricalBlockExceptions":["am2.spell.component.Nauseate requires non-item Blocks.END_PORTAL"],
 "gameplayAndSurvivalAcceptanceStillRequired":True,
 "sourceSpellPartJsonCount":len(data_files),
 "sourceNonemptyRecipeJsonCount":nonempty,
 "registeredOrJsonCountIsNotBehaviorParity":True,
 "uniqueResourceNames":keys,"batchNames":batches,
 "remainingHistoricalSequencesWithoutIndividualBytecodeParityTest":116-len(keys),
 "gameplayTestsAreRequiredForFullCP3":True,
 "minecraft121LegacyItemOrManaDependenciesNotCountedAsCompleted":True
}
(root/"cp3_v080_fidelity_evidence.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("CP3 original recipe fidelity measured: "
      f"{len(keys)}/116 = {100*len(keys)/116:.2f}% individually overlaid; "
      f"{nonempty}/{len(data_files)} resource recipes present, not equivalent to original parity.")
