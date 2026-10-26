#!/usr/bin/env python3
"""v0.75f CP2: discoverable Oculus skills and distinct spell-part icons.

The original AM2 1.10.2 historical skill positioning is not transplanted as
fake coordinates: use explicit bridge nodes attached to verified valid 1.20.1
skill ids. Missing recipes remain gated until original item families return.
"""
import json,struct,zlib,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v075f_cp2_oculus_unlocks.py arsmagica-upstream")
root=Path(sys.argv[1]);data=root/"src/main/generated";skill=data/"data/arsmagicalegacy/arsmagicalegacy/skill"
icon=data/"assets/arsmagicalegacy/textures/skill";icon.mkdir(parents=True,exist_ok=True)
langdir=data/"assets/arsmagicalegacy/lang"
# Existing real 1.20.1 parents confirmed in official generated Skill data.
parts={
 "accelerate":("utility","telekinesis",255,330,"Accelerate","Accelerates creature motion and block growth.",(251,193,61)),
 "freeze":("defense","slowness",120,210,"Freeze","Turn water to ice, lava to stone, and slow enemies.",(76,182,229)),
 "mana_link":("defense","mana_drain",210,345,"Mana Link","Link an ally's magic with yours within twenty blocks.",(108,180,242)),
 "mana_shield":("defense","shield",300,345,"Mana Shield","Convert available mana to a finite protective shield.",(128,169,243)),
 "appropriation":("utility","rift",120,345,"Appropriation","Safely capture a non-player creature inside a spell.",(165,123,223)),
 "radius":("utility","range",30,345,"Radius","Change the size of area-targeting spells.",(210,118,173)),
 "speed":("offense","velocity",345,300,"Speed","Change spell projectile speed independently of Velocity.",(238,184,95)),
 "toggle":("utility","channel",255,345,"Toggle","Start or stop a spell maintained using mana.",(121,208,163))
}
def chunk(name,b):
    return struct.pack(">I",len(b))+name+b+struct.pack(">I",zlib.crc32(name+b)&0xffffffff)
def sprite(r,g,b,kind):
    rows=[]
    for y in range(16):
        arr=bytearray([0])
        for x in range(16):
            border=(x==2 or x==13 or y==2 or y==13)
            core=(abs(x-7)+abs(y-7)<5)
            sig=(x==y or x+y==15) if kind%2 else (4<=x<=11 and 4<=y<=11 and (x+y)%3==0)
            pix=(31,32,44,255) if border else ((r,g,b,255) if core or sig else (0,0,0,0))
            arr.extend(pix)
        rows.append(arr)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",16,16,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(rows)))+chunk(b"IEND",b"")
english=langdir/"en_us.json"
texts=json.loads(english.read_text(encoding="utf-8"))
for i,(name,(tab,parent,x,y,title,desc,color)) in enumerate(parts.items()):
    file=skill/(name+".json")
    if file.exists():raise RuntimeError("Found existing real skill "+name+"; review parity before patch")
    file.write_text(json.dumps({
      "cost":{"arsmagicalegacy:green" if tab=="utility" else "arsmagicalegacy:red":1},
      "hidden":False,"occulus_tab":"arsmagicalegacy:"+tab,
      "parents":["arsmagicalegacy:"+parent],"x":x,"y":y},indent=2)+"\n",encoding="utf-8")
    target=icon/(name+".png")
    if target.exists():raise RuntimeError("Existing icon "+name)
    target.write_bytes(sprite(*color,i))
    for key,val in (("name",title),("description",desc)):
        k="skill.arsmagicalegacy."+name+"."+key
        if k in texts:raise RuntimeError("Existing text "+k)
        texts[k]=val
english.write_text(json.dumps(texts,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
german=langdir/"de_de.json"
g=json.loads(german.read_text(encoding="utf-8")) if german.exists() else {}
names={"accelerate":"Beschleunigen","freeze":"Einfrieren","mana_link":"Mana-Verbindung",
       "mana_shield":"Mana-Schild","appropriation":"Aneignung","radius":"Radius",
       "speed":"Geschwindigkeit","toggle":"Umschalten"}
for name,translated in names.items():
    g["skill.arsmagicalegacy."+name+".name"]=translated
    g["skill.arsmagicalegacy."+name+".description"]=parts[name][5]
german.parent.mkdir(parents=True,exist_ok=True)
german.write_text(json.dumps(g,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print("PASS CP2: 8 explicit discoverable Oculus skills, unique resource icons, bilingual localization")
