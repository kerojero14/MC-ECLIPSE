#!/usr/bin/env python3
"""CP14 v2.66: Restore original machine GUI artwork without changing
server-authoritative Menu slots or packet/button security.

Uses exact user-original PNG images (SHA256-verified JAR) when
AM2_ORIGINAL_JAR environment variable is provided at build.
CI without the original JAR receives deterministic ORIGINAL-STYLE
arcane GUI backgrounds generated with Python stdlib. It does NOT
silently claim 1:1 visual fidelity for fallback art.

Screens:
 - Magician's Workbench (256x242)
 - Calefactor (176x166)
 - Arcane Deconstructor (176x198)
 - Armor Imbuer (176x166)
 - Essence Refiner (176x166)
The real 1.20.1 GUI slots/progress bars/crafting buttons are drawn
on top of artwork and remain interactable. No new MenuTypes.
"""
from pathlib import Path
import sys,os,json,hashlib,zipfile,struct,zlib,math,re
if len(sys.argv)!=2:raise SystemExit("Usage: v266_cp14_original_machine_gui_backgrounds.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/client/gui"
assets=root/"src/main/resources/assets/arsmagicalegacy/textures/gui"
screens=[
 ("EclipseMagiciansWorkbenchScreen.java","magicians_workbench","magicians_workbench",256,242,(67,47,75)),
 ("EclipseCalefactorScreen.java","calefactorGui","calefactor",176,166,(99,47,24)),
 ("EclipseArcaneDeconstructorScreen.java","deconstruction_table_GUI","arcane_deconstructor",176,198,(43,69,85)),
 ("EclipseArmorImbuerScreen.java","ArmorUpgradeGUI","armor_imbuer",176,166,(83,44,98)),
 ("EclipseEssenceRefinerScreen.java","essenceExtractorGui_2","essence_refiner",176,166,(51,43,91))
]
jarPath=os.environ.get("AM2_ORIGINAL_JAR","").strip()
original=None
if jarPath:
 p=Path(jarPath).resolve()
 if not p.is_file():raise RuntimeError("AM2_ORIGINAL_JAR missing")
 sha=hashlib.sha256(p.read_bytes()).hexdigest()
 if sha!="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006":
  raise RuntimeError("AM2_ORIGINAL_JAR differs from verified user 1.10.2 JAR")
 original=zipfile.ZipFile(p)

def png(width,height,rgba):
 out=bytearray()
 for y in range(height):
  out.append(0)
  out.extend(rgba[(y*width)*4:((y+1)*width)*4])
 def chunk(name,value):
  return (struct.pack(">I",len(value))+name+value+
          struct.pack(">I",zlib.crc32(name+value)&0xffffffff))
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",
   struct.pack(">IIBBBBB",width,height,8,6,0,0,0))+chunk(
       b"IDAT",zlib.compress(bytes(out),9))+chunk(b"IEND",b"")

def fallback(w,h,base):
 W=H=256
 p=bytearray(W*H*4)
 def px(x,y,c):
  if 0<=x<W and 0<=y<H:
   at=(y*W+x)*4;p[at:at+4]=bytes(c)
 def rectangle(x,y,ww,hh,c):
  for yy in range(y,y+hh):
   for xx in range(x,x+ww):px(xx,yy,c)
 def border(x,y,ww,hh,c):
  for xx in range(x,x+ww):
   px(xx,y,c);px(xx,y+hh-1,c)
  for yy in range(y,y+hh):
   px(x,yy,c);px(x+ww-1,yy,c)
 # Actual GUI, not unrelated vanilla 54-slot chest skin.
 bg=tuple(max(0,int(c*.43)) for c in base)+(255,)
 outline=tuple(min(255,c+48) for c in base)+(255,)
 rectangle(0,0,w,h,bg);border(0,0,w,h,outline)
 rectangle(3,3,w-6,h-6,tuple(max(0,int(c*.56)) for c in base)+(255,))
 border(3,3,w-6,h-6,outline)
 # Arcane filigree above foreground slot layers; preserve readability.
 for cy in range(22,min(96,h-20),32):
  for cx in range(35,w-25,39):
   for j in range(32):
    angle=j*math.pi/16.
    x=int(cx+13*math.cos(angle))
    y=int(cy+13*math.sin(angle))
    px(x,y,tuple(min(255,c+76) for c in base)+(255,))
 for x in range(8,w-8,11):
  px(x,h-81,outline)
 return png(W,H,p)

evidence=[]
for javafile,oldgui,newname,width,height,tint in screens:
 path=src/javafile
 source=path.read_text(encoding="utf-8")
 # Insert RESOURCE location and preserve literal server-authorized slots.
 if "import net.minecraft.resources.ResourceLocation;" not in source:
  needle="import net.minecraft.world.entity.player.Inventory;"
  if source.count(needle)!=1:raise RuntimeError(javafile+" screen import drift")
  source=source.replace(needle,
      needle+"\nimport net.minecraft.resources.ResourceLocation;",1)
 constructor="    public "+javafile[:-5]+"("
 if source.count(constructor)!=1:
  raise RuntimeError(javafile+" screen constructor drift")
 source=source.replace(constructor,
   '''    private static final ResourceLocation CP14_BG =
        new ResourceLocation("arsmagicalegacy","textures/gui/cp14_'''+newname+'''.png");
'''+constructor,1)
 # The first base fill is a placeholder. The actual slots and
 #  progress/fuel overlays are left entirely intact.
 render="    @Override protected void renderBg(GuiGraphics gg,float partial,int"
 if render not in source:raise RuntimeError(javafile+" renderBg anchor drift")
 pos=source.index(render)
 start=source.index("        gg.fill(leftPos,topPos,leftPos+",pos)
 end=source.index("\n",start)
 old=source[start:end]
 if f"topPos+{height}" not in old or f"leftPos+{width}" not in old:
  raise RuntimeError(javafile+" GUI dimensions/source drift "+old)
 source=source[:start]+'''        gg.blit(CP14_BG,leftPos,topPos,0,0,imageWidth,imageHeight,256,256);'''+source[end:]
 # Remove only the old opaque flat-color background panel, never the
 #  slots, progress indicator, or buttons.
 for second in [
  "        gg.fill(leftPos+4,topPos+4,leftPos+172,topPos+80,0xff353346);\n",
  "        gg.fill(leftPos+4,topPos+4,leftPos+172,topPos+110,0xff353346);\n",
  "        gg.fill(leftPos+6,topPos+9,leftPos+247,topPos+87,0xff43364d);\n",
 ]:
  if second in source:
   source=source.replace(second,"",1)
 path.write_text(source,encoding="utf-8")
 img=assets/("cp14_"+newname+".png")
 img.parent.mkdir(parents=True,exist_ok=True)
 if img.exists():raise RuntimeError("CP14 machine GUI duplicate "+newname)
 mode="generated_arcane_fallback"
 if original is not None:
  key="assets/arsmagica2/textures/gui/"+oldgui+".png"
  blob=original.read(key)
  if not blob.startswith(b"\x89PNG\r\n\x1a\n"):
   raise RuntimeError("Original machine GUI PNG invalid: "+key)
  # The JAR SHA already confirms exact original supplied bytes.
  img.write_bytes(blob)
  mode="original_1_10_2_exact"
 else:
  img.write_bytes(fallback(width,height,tint))
 evidence.append({"screen":javafile,"originalFilename":oldgui+".png",
                  "output":str(img.relative_to(root)),
                  "mode":mode,"exactOriginal":mode=="original_1_10_2_exact",
                  "sha256":hashlib.sha256(img.read_bytes()).hexdigest()})
if original is not None:original.close()
(root/"cp14_v266_machine_gui_evidence.json").write_text(
 json.dumps({"checkpoint":"CP14 v2.66","screens":evidence,
             "serverMenusUnchanged":True,"actualForgeBuildRun":False},
            ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";text=props.read_text(encoding="utf-8")
if text.count("mod_version=1.5.0-restored.265")!=1:
 raise RuntimeError("CP14 v2.66 follows v2.65")
props.write_text(text.replace("mod_version=1.5.0-restored.265",
                             "mod_version=1.5.0-restored.266"),encoding="utf-8")
print("CP14 v2.66: five functional machine GUI backgrounds; original image bytes supplied="+str(bool(jarPath))+"; source only")
