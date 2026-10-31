#!/usr/bin/env python3
"""CP3 v0.81c: exact historical potion and wildcard dye ingredient sequences.

1.10.2 PotionTypes fields: f=NIGHT_VISION, h=INVISIBILITY,
o=SWIFTNESS, v=HEALING, x=HARMING, I=WEAKNESS.
Original user JAR sha256: 0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006.
Potion type was NBT in Minecraft 1.10.2 and stays typed NBT in 1.20.1;
blindly accepting any potion would make the historical recipes cheaper.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v081c_cp3_potion_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
folder=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
TAGS=root/"src/main/generated/data/arsmagicalegacy/tags/items"
TAGS.mkdir(parents=True,exist_ok=True)
SHA="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
def I(s):return "minecraft:"+s
def A(s):return "arsmagicalegacy:"+s
def E(s):return "affinity:"+s
def P(s):return "potion:"+s
# 1.10.2 Items.DYE (metadata 0..15) included cocoa beans, lapis, bone meal
# rather than the newer Minecraft white dye item. Preserve all 16 variants.
ORIGINAL_DYES=[
 "ink_sac","red_dye","green_dye","cocoa_beans","lapis_lazuli",
 "purple_dye","cyan_dye","light_gray_dye","gray_dye","pink_dye",
 "lime_dye","yellow_dye","light_blue_dye","magenta_dye","orange_dye",
 "bone_meal"]
SPECS={
 "blindness":("Blind",[A("black_rune"),P("weakness"),P("night_vision")]),
 "night_vision":("NightVision",[A("green_rune"),P("night_vision")]),
 "invisibility":("Invisiblity",[A("black_rune"),A("chimerite"),P("invisibility")]),
 "damage":("Damage",[E("ender"),I("iron_sword"),P("harming")]),
 "healing":("Healing",[E("life"),I("egg"),P("healing")]),
 "speed":("Speed",[E("lightning"),I("leather_boots"),I("carrot"),P("swiftness")]),
 "color":("Colour",[A("chimerite"),"dyes:original"]),
}
def step(value):
    if value.startswith("affinity:"):
        nbt={"arsmagicalegacy:affinity":A(value.split(":",1)[1])}
        part={"type":"forge:nbt","count":1,"item":A("affinity_essence"),"nbt":json.dumps(nbt,separators=(",",":"))}
    elif value.startswith("potion:"):
        # Exact potion NBT, not just minecraft:potion item identity.
        nbt={"Potion":I(value.split(":",1)[1])}
        part={"type":"forge:nbt","count":1,"item":I("potion"),"nbt":json.dumps(nbt,separators=(",",":"))}
    elif value=="dyes:original":
        part={"tag":A("original_dyes")}
    else:part={"item":value}
    return {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":part}
if __name__=="__main__":
    data={}
    for key,(old,items) in SPECS.items():
        f=folder/(key+".json")
        if not f.exists():raise RuntimeError("Expected real registry resource missing "+old+" -> "+key)
        obj=json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(obj.get("recipe"),list) or "reagents" not in obj:raise RuntimeError("Invalid resource "+key)
        data[key]=(f,obj)
    dyeFile=TAGS/"original_dyes.json"
    if dyeFile.exists():raise RuntimeError("Historical dye tag already exists; review for collision")
    dyeFile.write_text(json.dumps({"replace":False,"values":[I(s) for s in ORIGINAL_DYES]},indent=2)+"\n",encoding="utf-8")
    entries=[]
    for key,(old,items) in SPECS.items():
        f,obj=data[key]
        previous=obj["recipe"]
        obj["recipe"]=[step(item) for item in items]
        f.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        entries.append({"historicalClass":old,"modernId":key,"originalIngredients":items,"changed":previous!=obj["recipe"]})
    (root/"cp3_v081c_potions_dyes_evidence.json").write_text(
     json.dumps({"originalSha256":SHA,"originalDyes":ORIGINAL_DYES,"recipes":entries},indent=2)+"\n",encoding="utf-8")
    print("PASS CP3 v0.81c 7 potion/wildcard-dye original recipes, typed potion identities preserved")
