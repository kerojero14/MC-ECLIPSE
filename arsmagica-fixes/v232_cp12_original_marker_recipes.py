#!/usr/bin/env python3
"""CP12 v2.32 – exactly nine historical Crystal Marker grids plus the
six original alternate tier-2 dye conversion recipes.
Source: user-provided ArsMagica2-1.10.2-1.5.1-19.jar,
javap -c -p am2.defs.AMRecipes; each output metadata and each
prerequisite crystal marker were individually inspected.

1.20.1 uses the existing single AMItems.CRYSTAL_MARKER item and its
cp12MarkerType NBT to replace original 1.10.2 damage metadata.
Forge's partial_nbt ingredient prevents upgrades accepting wrong tiers.
Do not confuse this file with a passed Forge build.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v232_cp12_original_marker_recipes.py upstream")
root=Path(sys.argv[1]);recipes=root/"src/main/generated/data/arsmagicalegacy/recipes"
recipes.mkdir(parents=True,exist_ok=True)
A="arsmagicalegacy:"
M="minecraft:"
def item(name):return {"item":name}
def prereq(type_):
 return {"type":"forge:partial_nbt","item":A+"crystal_marker",
         "nbt":"{cp12MarkerType:"+str(type_)+"}"}
def output(type_):
 return {"item":A+"crystal_marker","count":1,
         "nbt":"{cp12MarkerType:"+str(type_)+"}"}
def shaped(type_,pattern,key):
 return {"type":"minecraft:crafting_shaped","category":"misc",
         "pattern":pattern,"key":key,"result":output(type_),
         "show_notification":True}
def shapeless(type_,before,dye):
 return {"type":"minecraft:crafting_shapeless","category":"misc",
         "ingredients":[prereq(before),item(M+dye+"_dye")],
         "result":output(type_)}
def write(id_,data):
 file=recipes/id_
 if file.exists():raise RuntimeError("Existing recipe collision "+str(file))
 file.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
# Exact original 1.10.2:
#   0 Yellow, 1 Blue, 7 Gray => [" G","GDG"," G"],
#   tier-2 2 Green, 4 Purple, 3 LightBlue => ["GDG","DED","GDG"]
#      with E=OUTPUT marker 1; tier3 5 Orange from marker4,
#      6 Red from marker3; SpellExport 8 from markers 5+6 and PURE core2.
base_dye={0:"yellow",1:"blue",7:"gray"}
tier2={2:("green",1),4:("purple",1),3:("light_blue",1)}
tier3={5:("orange",4),6:("red",3)}
for mode,dye in base_dye.items():
 write("crystal_marker_"+str(mode)+".json",
    shaped(mode,[" G","GDG"," G"],{
         "G":item(A+"topaz"),"D":item(M+dye+"_dye")}))
for mode,(dye,source) in tier2.items():
 write("crystal_marker_"+str(mode)+".json",
    shaped(mode,["GDG","DED","GDG"],{
         "G":item(A+"topaz"),"D":item(M+dye+"_dye"),
         "E":prereq(source)}))
for mode,(dye,source) in tier3.items():
 write("crystal_marker_"+str(mode)+".json",
    shaped(mode,["DSD","GEG","DSD"],{
         "S":item(A+"sunstone"),"G":item(A+"topaz"),
         "D":item(M+dye+"_dye"),"E":prereq(source)}))
write("crystal_marker_8.json",
    shaped(8,["C C","RPI","C C"],{
        "C":item(M+"cyan_dye"),"R":prereq(5),
        "I":prereq(6),"P":item(A+"pure_essence_core")}))
# Original createTier2GemConverstionRecipies() adds each
# destination 2/4/3 from either of the other two + matching dye.
for target,dye in ((2,"green"),(4,"purple"),(3,"light_blue")):
 for source in (2,4,3):
  if source==target:continue
  write("crystal_marker_"+str(source)+"_to_"+str(target)+".json",
        shapeless(target,source,dye))
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.231")!=1:
 raise RuntimeError("CP12 v2.32 must follow v2.31")
props.write_text(s.replace("mod_version=1.5.0-restored.231",
                           "mod_version=1.5.0-restored.232"),encoding="utf-8")
print("CP12 v2.32: 9 exact original Crystal Marker grids and 6 tier-2 dye conversions; source only")
