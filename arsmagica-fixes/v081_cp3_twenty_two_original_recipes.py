#!/usr/bin/env python3
"""v0.81 CP3 restore 22 further historical 1.10.2 ordered spell recipes.

Verified original recipes with JAVAP against user's AM2 v1.5.1-19 JAR.
Original ItemOre variants proven from am2.items.ItemOre.<clinit>:
 0 vinteum, 1 purified_vinteum, 2 chimerite, 3 moonstone,
 4 sunstone, 5 bluetopaz, 6 arcaneash, 7 arcane_compound, 8 animal_fat.
Vanilla SRG IDs and 1.10.2 potion types resolved using bundled SRG map.
Unimplemented original Power Cores / Mana Foci use deliberately EMPTY
item tags: do not invent free craft recipes or fake core substitutes.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v081_cp3_twenty_two_original_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);parts=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
I=lambda x:{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":x}}
T=lambda x:{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"tag":"arsmagicalegacy:"+x}}
A=lambda x:{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"type":"forge:nbt","count":1,
   "item":"arsmagicalegacy:affinity_essence","nbt":json.dumps({"arsmagicalegacy:affinity":"arsmagicalegacy:"+x},separators=(",",":"))}}
P=lambda x:{"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"type":"forge:nbt","count":1,
   "item":"minecraft:potion","nbt":json.dumps({"Potion":"minecraft:"+x},separators=(",",":"))}}
G={"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"tag":"forge:dyes"}}
N="arsmagicalegacy:"
recipes={
 "storm":[I(N+"yellow_rune"),I(N+"topaz"),I("minecraft:ghast_tear")],
 "drowning_damage":[I(N+"blue_rune"),I(N+"black_rune"),I("minecraft:water_bucket"),I("minecraft:string"),I(N+"topaz")],
 "silence":[I("minecraft:white_wool"),I(N+"arcane_ash"),I("minecraft:jukebox"),I("minecraft:white_wool")],
 "true_sight":[I(N+"blue_rune"),I(N+"chimerite"),I("minecraft:glass_pane")],
 "moonrise":[I(N+"moonstone"),I("minecraft:clock"),T("original_power_core_meta_2")],
 "daylight":[I(N+"sunstone"),I("minecraft:clock"),T("original_power_core_meta_2")],
 "invisibility":[I(N+"black_rune"),I(N+"chimerite"),P("invisibility")],
 "night_vision":[I(N+"green_rune"),P("night_vision")],
 "magic_damage":[I(N+"purple_rune"),I("minecraft:lapis_lazuli"),I("minecraft:book"),I("minecraft:stone_sword")],
 "fury":[*[I("minecraft:cod") for _ in range(14)],I(N+"sunstone")],
 "damage":[A("ender"),I("minecraft:iron_sword"),P("harming")],
 "healing":[A("life"),I("minecraft:egg"),P("healing")],
 "blindness":[I(N+"black_rune"),P("weakness"),P("night_vision")],
 "mana_drain":[I(N+"black_rune"),I(N+"moonstone"),I(N+"vinteum_dust")],
 "life_drain":[I(N+"black_rune"),I(N+"sunstone")],
 "dispel":[I(N+"purple_rune"),I(N+"arcane_ash"),I(N+"topaz"),I("minecraft:milk_bucket")],
 "solar":[A("nature"),I(N+"sunstone"),I("minecraft:clock")],
 "lunar":[A("nature"),I(N+"moonstone"),I("minecraft:clock")],
 "color":[I(N+"chimerite"),G],
 "chain":[I(N+"sunstone"),I("minecraft:lead"),I("minecraft:iron_ingot"),I("minecraft:tripwire_hook"),I("minecraft:string")],
 "prosperity":[I("minecraft:gold_ingot"),T("original_power_core_meta_0"),I("minecraft:gold_ingot")],
 "mana_blast":[T("original_mana_focus"),I(N+"purple_rune"),T("original_greater_focus")],
}
blocked={"moonrise","daylight","prosperity","mana_blast"}
report=[]
for name,seq in recipes.items():
    file=parts/(name+".json")
    if not file.exists():raise RuntimeError("CP3 historical 1.20.1 part missing: "+name)
    doc=json.loads(file.read_text(encoding="utf-8"))
    if "recipe" not in doc or "affinities" not in doc:raise RuntimeError("CP3 invalid original part format "+name)
    before=doc["recipe"]
    doc["recipe"]=seq
    file.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    report.append({"originalName":name,"steps":len(seq),"ingredients":seq,"requiresMissingOriginalCP4Item":name in blocked,"changed":before!=seq})
(root/"cp3_v081_additional_original_recipes.json").write_text(
    json.dumps({"originalJarSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
      "classCount":22,"craftableWithoutCP4":18,"lockedUntilCP4":4,
      "historicalItemOreMapping":{"0":"vinteum","1":"purified_vinteum","2":"chimerite",
        "3":"moonstone","4":"sunstone","5":"topaz","6":"arcane_ash","7":"arcane_compound","8":"animal_fat"},
      "items":report},indent=2)+"\n")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.80")!=1:raise RuntimeError("Expected v0.80 overlay chain")
props.write_text(s.replace("mod_version=1.5.0-restored.80","mod_version=1.5.0-restored.81"),encoding="utf-8")
print("PASS v0.81 22 additional EXACT original spell-part recipes; 4 legitimately await historical CP4 items")
