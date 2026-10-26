#!/usr/bin/env python3
"""CP3 v0.79: original AM2 1.10.2 spell-part altar recipes, batch three.

Decompiled from the user's original 1.10.2 v1.5.1-19 JAR (not copied
from reconstructed guesses). Minecraft item IDs resolved against old SRG
Items/Blocks assignments. No new spell ID or substitute recipe invented.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v079_cp3_recipes.py arsmagica-upstream")
root=Path(sys.argv[1]);data=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
# Every array is getRecipe() sequence from the original 1.10.2 AM2 .jar.
recipes={
 "absorption":["arsmagicalegacy:yellow_rune","minecraft:golden_apple","minecraft:shield"],
 "banish_rain":["arsmagicalegacy:blue_rune","minecraft:gold_ingot"],
 "disarm":["arsmagicalegacy:orange_rune","minecraft:iron_sword"],
 "physical_damage":["arsmagicalegacy:red_rune","minecraft:iron_sword"],
 "plow":["arsmagicalegacy:green_rune","minecraft:stone_hoe"],
 "forge":["arsmagicalegacy:red_rune","minecraft:furnace"],
 "melt_armor":["minecraft:sponge"],
 "reflect":["arsmagicalegacy:white_rune","minecraft:glass","minecraft:iron_block"],
 "swift_swim":["arsmagicalegacy:blue_rune","minecraft:cod","minecraft:fishing_rod"],
 "water_breathing":["arsmagicalegacy:blue_rune","minecraft:sugar_cane"],
 "haste":["arsmagicalegacy:yellow_rune","minecraft:redstone","minecraft:glowstone_dust"],
 "entangle":["arsmagicalegacy:green_rune","minecraft:vine","minecraft:slime_ball"],
 "plant":["arsmagicalegacy:green_rune","minecraft:wheat_seeds","minecraft:oak_sapling","minecraft:wheat_seeds"],
}
historical_fields={
 "absorption":["EnumDyeColor.YELLOW","field_151153_ao = golden_apple","field_185159_cQ = shield"],
 "banish_rain":["EnumDyeColor.BLUE","field_151043_k = gold_ingot"],
 "disarm":["EnumDyeColor.ORANGE","field_151040_l = iron_sword"],
 "physical_damage":["EnumDyeColor.RED","field_151040_l = iron_sword"],
 "plow":["EnumDyeColor.GREEN","field_151018_J = stone_hoe"],
 "forge":["EnumDyeColor.RED","Blocks.field_150460_al = furnace"],
 "melt_armor":["Blocks.field_150360_v = sponge"],
 "reflect":["EnumDyeColor.WHITE","Blocks.field_150359_w = glass","Blocks.field_150339_S = iron_block"],
 "swift_swim":["EnumDyeColor.BLUE","field_151115_aP = fish (default COD)","field_151112_aM = fishing_rod"],
 "water_breathing":["EnumDyeColor.BLUE","field_151120_aE = reeds (sugar_cane)"],
 "haste":["EnumDyeColor.YELLOW","field_151137_ax = redstone","field_151114_aO = glowstone_dust"],
 "entangle":["EnumDyeColor.GREEN","Blocks.field_150395_bd = vine","field_151123_aH = slime_ball"],
 "plant":["EnumDyeColor.GREEN","field_151014_N = wheat_seeds","Blocks.field_150345_g = oak sapling","field_151014_N = wheat_seeds"],
}
assert set(recipes)==set(historical_fields)
report=[]
for name,ingredients in recipes.items():
    path=data/(name+".json")
    if not path.is_file():raise RuntimeError("Missing registered spell-part resource "+name)
    record=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(record.get("recipe"),list):
        raise RuntimeError("No original-shaped recipe array "+name)
    if not all(k in record for k in ("affinities","manaCost","reagents")):
        raise RuntimeError("Refuse incomplete spell-part JSON "+name)
    prev=record["recipe"]
    new=[{"type":"arsmagicalegacy:ingredient","count":1,
          "ingredient":{"item":i}} for i in ingredients]
    record["recipe"]=new
    path.write_text(json.dumps(record,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    report.append({"part":name,"source":historical_fields[name],
                   "items":ingredients,"wasUncraftable":not bool(prev),
                   "changed":prev!=new})
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
old="mod_version=1.5.0-restored.78"
if s.count(old)!=1:raise RuntimeError("CP3 v0.79 expects v0.78 stacked base")
p.write_text(s.replace(old,"mod_version=1.5.0-restored.79"),encoding="utf-8")
(root/"cp3_v079_original_recipes.json").write_text(json.dumps({
 "originalJarSha256":"0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006",
 "source":"Actual 1.10.2 am2.spell.component.X.getRecipe() javap bytecode",
 "entries":report},indent=2)+"\n",encoding="utf-8")
print("PASS CP3 v0.79 restored",len(report),"original ordered altar recipes;",
      sum(x["changed"] for x in report),"changed;",
      sum(x["wasUncraftable"] for x in report),"previously unavailable recipes unlocked")
