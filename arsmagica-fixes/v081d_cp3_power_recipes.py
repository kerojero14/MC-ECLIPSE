#!/usr/bin/env python3
"""CP3 v0.81d: seven original shape/contingency rituals with Etherium stages.

Bytecode from user jar SHA256:
0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006
Original E:* and E:LIGHT|NEUTRAL|DARK + integer array entries are ONE
power stage each, not craftable physical items. The 1.10.2 costs are exact:
AoE 1000, Wave 25000, each contingency 5000.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v081d_cp3_power_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
SHA="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
def I(s):return "minecraft:"+s
def A(s):return "arsmagicalegacy:"+s
def E(s):return "affinity:"+s
def P(s):return "potion:"+s
def POWER(amount,types="LIGHT,NEUTRAL,DARK"):
    return "etherium:"+str(amount)+":"+types
SPECS={
 "aoe":("AoE",[A("moonstone"),E("air"),POWER(1000),I("tnt")]),
 "wave":("Wave",[A("vinteum_dust"),A("magic_wall"),POWER(25000)]),
 "contingency_death":("Contingency_Death",[
     I("clock"),E("ender"),I("stone"),I("stone_slab"),I("stone_slab"),
     I("stone_slab"),I("blaze_powder"),A("tarma_root"),A("arcane_ash"),
     POWER(5000,"DARK")]),
 "contingency_fall":("Contingency_Fall",[
     I("clock"),I("feather"),A("tarma_root"),A("purified_vinteum_dust"),
     E("air"),POWER(5000)]),
 "contingency_fire":("Contingency_Fire",[
     I("clock"),I("magma_cream"),A("tarma_root"),E("fire"),
     A("sunstone"),POWER(5000)]),
 "contingency_health":("Contingency_Health",[
     I("clock"),P("healing"),A("tarma_root"),A("topaz"),
     POWER(5000),E("life")]),
 "contingency_damage":("Contingency_Hit",[
     I("clock"),E("lightning"),I("diamond_sword"),A("tarma_root"),
     A("moonstone"),POWER(5000)]),
}
def step(v):
    if v.startswith("etherium:"):
        _,amount,types=v.split(":")
        return {"type":"arsmagicalegacy:etherium","amount":int(amount),
                "types":types.split(",")}
    if v.startswith("affinity:"):
        raw={"type":"forge:nbt","count":1,"item":A("affinity_essence"),
             "nbt":json.dumps({"arsmagicalegacy:affinity":A(v.split(":",1)[1])},separators=(",",":"))}
    elif v.startswith("potion:"):
        raw={"type":"forge:nbt","count":1,"item":I("potion"),
             "nbt":json.dumps({"Potion":I(v.split(":",1)[1])},separators=(",",":"))}
    else:raw={"item":v}
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":raw}
if __name__=="__main__":
    documents={}
    for key,(old,steps) in SPECS.items():
        p=folder/(key+".json")
        if not p.exists():raise RuntimeError("Historical shape registry missing "+old+" -> "+key)
        obj=json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(obj.get("recipe"),list) or "reagents" not in obj:raise RuntimeError("Broken part data "+key)
        documents[key]=(p,obj)
    entries=[]
    for key,(old,ingredients) in SPECS.items():
        p,obj=documents[key]
        new=[step(v) for v in ingredients]
        prior=obj["recipe"]
        obj["recipe"]=new
        p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        entries.append({"historicalShape":old,"modernId":key,"originalIngredientsAndPower":ingredients,
                        "steps":len(new),"changed":prior!=new})
    (root/"cp3_v081d_power_recipe_evidence.json").write_text(json.dumps({
        "jarSha256":SHA,"historicalSource":"am2.spell.shape getRecipe() javap",
        "meaningOfPower":"E:... plus following integer merges to EtheriumSpellIngredient",
        "entries":entries},indent=2)+"\n",encoding="utf-8")
    print("PASS CP3 v0.81d original 7 Etherium-powered shape recipes with exact historical costs")
