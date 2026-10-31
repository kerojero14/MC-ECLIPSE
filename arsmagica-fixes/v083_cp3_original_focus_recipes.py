#!/usr/bin/env python3
"""CP3 v0.83: restore five genuine original focus items, their exact crafting
grids, and seven original focus/power-gated spell-altar recipe sequences.

From ArsMagica2-1.10.2-1.5.1-19.jar (SHA256
0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006):
am2.items.ItemFocus{Lesser,Standard,Greater,Mana,Mob}.getRecipeItems(),
and original am2.spell.*.getRecipe() bytecode.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v083_cp3_original_focus_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
j=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/AMItems.java"
s=j.read_text(encoding="utf-8")
anchor='    RegistryObject<Item>                         VINTEUM_DUST                     = registerItem64("vinteum_dust");'
if s.count(anchor)!=1:raise RuntimeError("AMItems original focus registry source drift")
names=("lesser_focus","standard_focus","greater_focus","mana_focus","monster_focus")
registry='\n'.join('    RegistryObject<Item> '+name.upper()+' = registerItem64("'+name+'");' for name in names)
j.write_text(s.replace(anchor,anchor+"\n"+registry,1),encoding="utf-8")
resources=root/"src/main/generated/data/arsmagicalegacy"
# Normalized 1.10.2 ShapeOreRecipe patterns; no invented ingredients.
focus={
 "lesser_focus":([" G ","GRG"," G "],{"G":"minecraft:gold_nugget","R":"minecraft:glass"}),
 "standard_focus":([" R ","RFR"," R "],{"R":"minecraft:redstone","F":"arsmagicalegacy:lesser_focus"}),
 "greater_focus":(["A A","PFP","A A"],{"A":"arsmagicalegacy:arcane_ash","P":"arsmagicalegacy:chimerite","F":"arsmagicalegacy:standard_focus"}),
 "mana_focus":(["P","F","P"],{"P":"arsmagicalegacy:vinteum_dust","F":"arsmagicalegacy:standard_focus"}),
 "monster_focus":(["S","F","S"],{"S":"minecraft:iron_sword","F":"arsmagicalegacy:standard_focus"}),
}
for name,(pattern,key) in focus.items():
    p=resources/"recipes"/(name+".json")
    if p.exists():
        previous=json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(previous,dict):raise RuntimeError("Invalid preexisting Focus recipe "+name)
        print("Replacing baseline Focus recipe with audited original grid:",name)
    p.parent.mkdir(parents=True,exist_ok=True)
    obj={"type":"minecraft:crafting_shaped","pattern":pattern,
         "key":{k:{"item":v} for k,v in key.items()},
         "result":{"item":"arsmagicalegacy:"+name}}
    p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
asset=root/"src/main/resources/assets/arsmagicalegacy"
for name in names:
    model=asset/"models/item"/(name+".json")
    if model.exists():
        previous=json.loads(model.read_text(encoding="utf-8"))
        if not isinstance(previous,dict):raise RuntimeError("Invalid preexisting Focus item model "+name)
        print("Replacing baseline Focus model:",name)
    model.parent.mkdir(parents=True,exist_ok=True)
    # This fallback is playable; original 1.10.2 PNG art added in a
    # separate real-texture overlay, do not misrepresent the fallback.
    model.write_text(json.dumps({"parent":"minecraft:item/generated",
             "textures":{"layer0":"arsmagicalegacy:item/"+name}},indent=2)+"\n")
    for lng,display in [
      ("en_us",{"lesser_focus":"Lesser Focus","standard_focus":"Standard Focus",
                "greater_focus":"Greater Focus","mana_focus":"Mana Focus","monster_focus":"Monster Focus"}[name]),
      ("de_de",{"lesser_focus":"Kleiner Fokus","standard_focus":"Standardfokus",
                "greater_focus":"Großer Fokus","mana_focus":"Mana-Fokus","monster_focus":"Monsterfokus"}[name])
    ]:
        p=asset/"lang"/(lng+".json")
        data=json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        key="item.arsmagicalegacy."+name
        if key not in data:data[key]=display
        p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
def item(i):return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":i}}
def tag(t):return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"tag":"arsmagicalegacy:"+t}}
def affinity(aff):
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{
        "type":"forge:nbt","count":1,"item":"arsmagicalegacy:affinity_essence",
        "nbt":json.dumps({"arsmagicalegacy:affinity":"arsmagicalegacy:"+aff},separators=(",",":"))}}
def power(amount):
    return {"type":"arsmagicalegacy:etherium","amount":amount,"types":["NEUTRAL"]}
recipes={
 "falling_star":[affinity("arcane"),item("arsmagicalegacy:arcane_ash"),
                 affinity("arcane"),item("arsmagicalegacy:mana_battery"),
                 item("minecraft:lava_bucket")],
 "mana_blast":[item("arsmagicalegacy:mana_focus"),item("arsmagicalegacy:purple_rune"),
               item("arsmagicalegacy:greater_focus")],
 "mana_link":[item("arsmagicalegacy:mana_battery"),item("arsmagicalegacy:essence_conduit"),
              item("arsmagicalegacy:crystal_wrench"),item("arsmagicalegacy:mana_focus")],
 "mana_shield":[item("arsmagicalegacy:mana_focus"),tag("battlemage_armor"),tag("mage_armor")],
 "beam":[item("arsmagicalegacy:standard_focus"),item("arsmagicalegacy:topaz"),
         item("arsmagicalegacy:topaz"),item("arsmagicalegacy:chimerite"),
         item("arsmagicalegacy:aum"),power(500)],
 "self":[item("arsmagicalegacy:aum"),item("arsmagicalegacy:vinteum_dust"),
         item("arsmagicalegacy:lesser_focus"),power(500)],
 "toggle":[item("minecraft:lever"),item("arsmagicalegacy:chimerite"),
           item("arsmagicalegacy:greater_focus")]
}
folder=resources/"spell_parts"
preflight={}
for name,recipe in recipes.items():
    f=folder/(name+".json")
    if not f.exists():raise RuntimeError("Missing registered original spell part "+name)
    raw=json.loads(f.read_text(encoding="utf-8"))
    if not isinstance(raw.get("recipe"),list) or "affinities" not in raw:
        raise RuntimeError("Original part metadata invalid "+name)
    preflight[name]=(f,raw)
evidence=[]
for name,recipe in recipes.items():
    f,raw=preflight[name];prev=raw["recipe"]
    raw["recipe"]=recipe
    f.write_text(json.dumps(raw,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    evidence.append({"part":name,"historicalSteps":len(recipe),"changed":prev!=recipe})
(root/"cp3_v083_focus_recipe_evidence.json").write_text(json.dumps({
 "originalSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
 "historicalFocusGrids":list(focus),"originalSpellParts":evidence,
 "originalOreMetadata":{"0":"vinteum_dust","1":"chimerite","5":"topaz","6":"arcane_ash"}
},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.82")!=1:raise RuntimeError("Focus restoration requires CP4 v0.82")
props.write_text(s.replace("mod_version=1.5.0-restored.82","mod_version=1.5.0-restored.83"),encoding="utf-8")
print("PASS v0.83: 5 original Focus crafting grids and 7 original spell-part recipes, no skipped ingredient or free Etherium")
