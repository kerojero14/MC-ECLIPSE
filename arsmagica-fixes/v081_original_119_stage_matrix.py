#!/usr/bin/env python3
"""Complete 119-class historical SpellCraft recipe-stage acceptance matrix.

Source lengths were extracted from exact original user 1.10.2 JAR with
javap -c -p getRecipe(). Original shape/etherium entries are *not*
necessarily item ingredients. A matching length is a structural
check, NOT recipe-ingredient parity or game-tested craftability.
"""
import sys,json,re
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v081_original_119_stage_matrix.py arsmagica-upstream")
root=Path(sys.argv[1])
source={
 "component":"""Absorption:3 Accelerate:3 Appropriation:3 AstralDistortion:2 Attract:2 BanishRain:2 Blind:3 Blink:2 Blizzard:4 Charm:3 ChronoAnchor:3 CreateWater:2 Daylight:3 Dig:3 Disarm:2 Dispel:4 DivineIntervention:3 Drought:3 Drown:5 EnderIntervention:5 Entangle:3 FallingStar:5 FireDamage:3 FireRain:5 Flight:3 Fling:2 Forge:2 Freeze:2 FrostDamage:3 Fury:15 GravityWell:3 Grow:2 HarvestPlants:2 Haste:3 Heal:2 Ignition:2 Invisiblity:3 Knockback:2 Leap:2 Levitation:2 LifeDrain:2 LifeTap:2 Light:4 LightningDamage:4 MagicDamage:4 ManaBlast:3 ManaDrain:3 ManaLink:4 ManaShield:3 Mark:2 MeltArmor:1 Moonrise:3 Nauseate:1 NightVision:2 PhysicalDamage:2 PlaceBlock:4 Plant:4 Plow:2 RandomTeleport:2 Recall:4 Reflect:3 Regeneration:2 Repel:2 Rift:4 ScrambleSynapses:0 Shield:2 Shrink:6 Silence:4 Slow:2 Slowfall:2 Storm:3 Summon:7 SwiftSwim:3 Telekinesis:3 Transplace:4 TrueSight:3 WaterBreathing:2 WateryGrave:3 WizardsAutumn:4""",
 "shape":"""AoE:5 Beam:7 Binding:7 Chain:5 Channel:5 Contingency_Death:11 Contingency_Fall:7 Contingency_Fire:7 Contingency_Health:7 Contingency_Hit:7 MissingShape:None Projectile:3 Rune:7 Self:5 Toggle:3 Touch:4 Wall:7 Wave:4 Zone:4""",
 "modifier":"""Bounce:2 BuffPower:8 Colour:2 Damage:3 Dismembering:3 Duration:2 FeatherTouch:3 Gravity:2 Healing:3 Lunar:3 MiningPower:2 MissingModifier:None Piercing:3 Prosperity:3 Radius:3 Range:4 RuneProcs:5 Solar:3 Speed:4 TargetNonSolidBlocks:5 VelocityAdded:4"""
}
aliases={"Blind":"blindness","Drown":"drowning_damage","HarvestPlants":"harvest",
         "Invisiblity":"invisibility","Nauseate":"nausea","Slow":"slowness",
         "Slowfall":"slow_falling","BuffPower":"effect_power","Colour":"color",
         "VelocityAdded":"velocity","TargetNonSolidBlocks":"target_non_solid_blocks",
         "FeatherTouch":"silk_touch","AoE":"aoe"}
base=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
rows=[]
for category,formatted in source.items():
    for token in formatted.split():
        klass,n=token.split(":")
        expected=None if n=="None" else int(n)
        res=aliases.get(klass,re.sub(r'(?<!^)(?=[A-Z])','_',klass).lower().replace("__","_"))
        path=base/(res+".json")
        if expected is None:
            status="HISTORICAL_SENTINEL"
            actual=None
        elif not path.exists():
            status="MISSING_DATA"
            actual=None
        else:
            doc=json.loads(path.read_text(encoding="utf-8"))
            recipe=doc.get("recipe")
            if not isinstance(recipe,list):raise RuntimeError(f"Malformed {path}")
            actual=len(recipe)
            if expected==0:
                status="INTENTIONALLY_EMPTY" if actual==0 else "ORIGINAL_EMPTY_MISMATCH"
            elif expected==actual:
                status="STAGE_COUNT_ALIGNED_NOT_INGREDIENT_PARITY"
            else: status="STAGE_COUNT_MISMATCH"
        rows.append({"category":category,"originalClass":klass,"spellPartId":res,
                     "originalGetRecipeEntries":expected,
                     "portedRecipeEntries":actual,"status":status})
assert len(rows)==119
assert sum(x["originalGetRecipeEntries"] is not None and x["originalGetRecipeEntries"]>0 for x in rows)==116
by_status={s:sum(r["status"]==s for r in rows) for s in sorted(set(r["status"] for r in rows))}
report={"jarSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
        "classes":119,"originalNonemptyRecipes":116,
        "stageCountMatchesAreNotFullRecipeOrSurvivalParity":True,
        "totals":by_status,"entries":rows}
out=root/"cp3_v081_original_119_stage_matrix.json"
out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print("PASS CP3 119-class original slot-count matrix",by_status)
for r in rows:
    if r["status"] in ("MISSING_DATA","STAGE_COUNT_MISMATCH","ORIGINAL_EMPTY_MISMATCH"):
        print("OPEN",r["category"],r["originalClass"],r["spellPartId"],
              r["originalGetRecipeEntries"],r["portedRecipeEntries"])
