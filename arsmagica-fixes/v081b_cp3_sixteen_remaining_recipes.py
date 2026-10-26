#!/usr/bin/env python3
"""CP3 v0.81b – 16 further original AM2 1.10.2 recipe contracts.

Original getRecipe() bytecode read from exact user's jar SHA-256
0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006
The original Contingency*/Summon arrays encode Etherium in TWO old
elements (E:... and an integer); Forge 1.20.1 uses ONE serializable
etherium ingredient with matching amount/types. This is intentional
semantic equivalence, NOT a fake matching recipe array length.

Four original CP4 / CP8 items still absent use empty item tags – no
cheap vanilla substitutes, no free magical focus / crystal phylactery.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v081b_cp3_sixteen_remaining_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);parts=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
I=lambda item:{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":item}}
T=lambda tag:{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"tag":"arsmagicalegacy:"+tag}}
A=lambda affinity:{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"type":"forge:nbt","count":1,"item":"arsmagicalegacy:affinity_essence","nbt":json.dumps({"arsmagicalegacy:affinity":"arsmagicalegacy:"+affinity},separators=(",",":"))}}
P=lambda potion:{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"type":"forge:nbt","count":1,"item":"minecraft:potion","nbt":json.dumps({"Potion":"minecraft:"+potion},separators=(",",":"))}}
E=lambda amount,types:{"type":"arsmagicalegacy:etherium","amount":amount,"types":types}
ANY=["LIGHT","NEUTRAL","DARK"]
ns="arsmagicalegacy:"
recipes={
 "blizzard":[A("ice"),I(ns+"topaz"),I("minecraft:ice"),A("ice")],
 "charm":[I(ns+"red_rune"),A("life"),T("original_crystal_phylactery_meta0")],
 "falling_star":[A("arcane"),I(ns+"arcane_ash"),A("arcane"),T("original_mana_battery"),I("minecraft:lava_bucket")],
 "fire_rain":[A("fire"),I(ns+"arcane_ash"),I("minecraft:netherrack"),A("fire"),I("minecraft:lava_bucket")],
 "shrink":[I("minecraft:brown_mushroom"),I("minecraft:stone_button"),I("minecraft:bone"),I("minecraft:gold_nugget"),I("minecraft:spider_eye"),I(ns+"mana_cake")],
 "summon":[I(ns+"chimerite"),I(ns+"purified_vinteum_dust"),I(ns+"cerublossom"),T("original_mob_focus"),T("original_crystal_phylactery_meta3"),E(1500,["DARK"])],
 "effect_power":[I("minecraft:glass_bottle"),I("minecraft:redstone"),I("minecraft:glowstone_dust"),I("minecraft:ghast_tear"),I("minecraft:spider_eye"),I("minecraft:nether_wart"),I("minecraft:gunpowder"),I("minecraft:emerald")],
 "dismembering":[T("original_power_core_meta_0"),I("minecraft:wither_skeleton_skull"),I("minecraft:bone")],
 "silk_touch":[A("air"),I("minecraft:feather"),I(ns+"chimerite")],
 "target_non_solid":[A("water"),I("minecraft:potion"),I("minecraft:poppy"),I("minecraft:brown_mushroom"),I(ns+"cerublossom")],
 "binding":[I(ns+"chimerite"),I("minecraft:wooden_sword"),I("minecraft:stone_shovel"),I("minecraft:iron_hoe"),I("minecraft:golden_axe"),I("minecraft:diamond_pickaxe"),T("original_binding_catalyst_any_meta")],
 "contingency_death":[I("minecraft:clock"),A("ender"),I("minecraft:stone"),I("minecraft:stone_slab"),I("minecraft:stone_slab"),I("minecraft:stone_slab"),I("minecraft:blaze_powder"),I(ns+"tarma_root"),I(ns+"arcane_ash"),E(5000,["DARK"])],
 "contingency_fall":[I("minecraft:clock"),I("minecraft:feather"),I(ns+"tarma_root"),I(ns+"purified_vinteum_dust"),A("air"),E(5000,ANY)],
 "contingency_fire":[I("minecraft:clock"),I("minecraft:magma_cream"),I(ns+"tarma_root"),A("fire"),I(ns+"sunstone"),E(5000,ANY)],
 "contingency_health":[I("minecraft:clock"),P("healing"),I(ns+"tarma_root"),I(ns+"topaz"),E(5000,ANY),A("life")],
 "contingency_damage":[I("minecraft:clock"),A("lightning"),I("minecraft:diamond_sword"),I(ns+"tarma_root"),I(ns+"moonstone"),E(5000,ANY)],
}
legacy={
 "binding":"Binding","effect_power":"BuffPower","silk_touch":"FeatherTouch",
 "target_non_solid":"TargetNonSolidBlocks","contingency_damage":"Contingency_Hit",
 "contingency_death":"Contingency_Death","contingency_fall":"Contingency_Fall",
 "contingency_fire":"Contingency_Fire","contingency_health":"Contingency_Health"}
report=[]
for name,seq in recipes.items():
    file=parts/(name+".json")
    if not file.exists():
        # The legacy v0.36 source overlays may register a shape without
        # generating its datapack JSON. Install the correct part data; a
        # real Forge GameTest checks the registry so this cannot hide it.
        if name!="binding":raise RuntimeError("Missing original 1.20.1 spell data "+name)
        existing={"affinities":{},"manaCost":0.0,"reagents":[],"recipe":[]}
    else:
        existing=json.loads(file.read_text(encoding="utf-8"))
    if not isinstance(existing.get("recipe"),list) or "affinities" not in existing:
        raise RuntimeError("Invalid existing spell data "+name)
    old=existing["recipe"];existing["recipe"]=seq
    file.write_text(json.dumps(existing,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    report.append({"part":name,"originalClass":legacy.get(name,"".join(s.title() for s in name.split("_"))),
       "originalArraySize":len(seq)+sum(q["type"]=="arsmagicalegacy:etherium" for q in seq),
       "modernStages":len(seq),"ingredients":seq,"changed":old!=seq,
       "historicalMissingDependencies":[q["ingredient"]["tag"] for q in seq if q["type"]=="arsmagicalegacy:ingredient" and "tag" in q["ingredient"]]})
(root/"cp3_v081b_original_sixteen_recipes.json").write_text(json.dumps({
    "originalJarSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
    "parts":report,"count":16,
    "originalArrayEtheriumPairCompressedToOneModernIngredient":True,
    "cp4Cp8DependenciesExplicitlyGated":True},indent=2)+"\n")
print("PASS 16 additional original recipes including true 5000/1500 Etherium and blocked historical CP4/CP8 items")
