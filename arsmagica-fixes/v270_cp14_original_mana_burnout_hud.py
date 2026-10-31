#!/usr/bin/env python3
"""CP14 v2.70 – historical Mana / Burnout HUD sprites and safe bars.

Original user's 1.10.2 JAR provides textures/gui_icons:
  Mana_Bar.png    219x219 (nonempty pixels in top 34 rows)
  Mana_Level.png  210x210 (nonempty top 62 rows)
  Fatigue_Bar.png 219x219 (nonempty top 34)
  Fatigue_Level.png 210x210 (nonempty top 58).
The 1.20.1 Forge port currently paints the same bar.png cyan or red;
these sprites return the ORIGINAL design, keeping the established
BetterHudLib moveable 80x10 positioning and game capability logic.

AM2_ORIGINAL_JAR exact SHA256 supplied => actual four original PNGs.
CI without copyrighted original JAR => generated, clearly declared
fall-back art with identical atlas dimensions and valid alpha.
All numeric ratios are finite, nonnegative and clamped to 1, and a
zero-percent bar has NO negative blit width. No GUI class is duplicated.
"""
from pathlib import Path
import sys,zipfile,hashlib,os,struct,zlib,json,math
if len(sys.argv)!=2:raise SystemExit("Usage: v270_cp14_original_mana_burnout_hud.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy/textures/hud"
def alter(path,a,b):
 p=base/path;s=p.read_text(encoding="utf-8")
 if s.count(a)!=1:raise RuntimeError("CP14 v2.70 HUD Java anchor changed: "+path+" "+repr(a[:80]))
 p.write_text(s.replace(a,b,1),encoding="utf-8")

# Preserve the original new XpHUD behavior but clamp its shared ratio.
alter("client/hud/AbstractHUD.java",
 '''        int relWidth = 0;
        if (maxValue != 0) {
            relWidth = (int) Math.ceil(Math.max(width * (value / maxValue), 0));
        }''',
 '''        double fraction = cp14Fraction(value,maxValue);
        int relWidth = (int) Math.ceil(Math.max(0, width-3) * fraction);''')
alter("client/hud/AbstractHUD.java",
 '''        graphics.blit(BAR_TEXTURE, x + 2, y + 2, 2, height + 1, relWidth - 1, height - 3);''',
 '''        if(relWidth > 0 && height > 3)
            graphics.blit(BAR_TEXTURE, x + 2, y + 2,
                          2, height + 1, relWidth, height - 3);''')
alter("client/hud/AbstractHUD.java",
 '''    @Override
    protected void onPositionUpdate''',
 '''    /** Prevent invalid meter capacity and nonfinite network values
     * from drawing pixels beyond configured HUD bounds.
     */
    public static double cp14Fraction(double value,double maximum){
        if(!Double.isFinite(value)||!Double.isFinite(maximum)
            ||maximum<=0d)return 0d;
        return Math.min(1d,Math.max(0d,value/maximum));
    }

    /** Faithfully display user's original 1.10.2 bar sprites;
     * 219x34 border and 210x62 fill are logical subimages of the
     * original 219x219 / 210x210 atlases. Rendering is modern 80x10
     * so BetterHudLib drag anchors and HUD configuration do not drift.
     */
    protected void cp14RenderOriginalBar(GuiGraphics graphics,int x,int y,
                  int width,int height,double current,double maximum,
                  boolean fatigue){
        if(width<=4||height<=4)return;
        ResourceLocation bg=new ResourceLocation(ArsMagicaAPI.MOD_ID,
            fatigue?"textures/hud/cp14_fatigue_bar.png":
                    "textures/hud/cp14_mana_bar.png");
        ResourceLocation fill=new ResourceLocation(ArsMagicaAPI.MOD_ID,
            fatigue?"textures/hud/cp14_fatigue_level.png":
                    "textures/hud/cp14_mana_level.png");
        graphics.blit(bg,x,y,width,height,0f,0f,219,34,219,219);
        double ratio=cp14Fraction(current,maximum);
        int draw=(int)Math.round((width-4)*ratio);
        if(draw<=0)return;
        int sourceWidth=Math.max(1,Math.min(210,(int)Math.ceil(210d*ratio)));
        graphics.blit(fill,x+2,y+2,draw,height-4,
            0f,0f,sourceWidth,fatigue?58:62,210,210);
    }

    @Override
    protected void onPositionUpdate''')
alter("client/hud/ManaHUD.java",
 '''            renderBar(graphics, 0, 0, getWidth(), getHeight(), mana, maxMana, 0x99FFFF);''',
 '''            cp14RenderOriginalBar(graphics,0,0,getWidth(),getHeight(),
                                  mana,maxMana,false);''')
alter("client/hud/BurnoutHUD.java",
 '''            renderBar(graphics, 0, 0, getWidth(), getHeight(), burnout, maxBurnout, 0x880000);''',
 '''            cp14RenderOriginalBar(graphics,0,0,getWidth(),getHeight(),
                                  burnout,maxBurnout,true);''')

def pack_png(width,height,pixels):
 rows=bytearray()
 for y in range(height):
  rows.append(0);rows.extend(pixels[y*width*4:(y+1)*width*4])
 def chunk(name,data):
  return struct.pack(">I",len(data))+name+data+struct.pack(">I",zlib.crc32(name+data)&0xffffffff)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(bytes(rows),9))+chunk(b"IEND",b"")
def fallback(width,height,bar,red):
 px=bytearray(width*height*4)
 lineH=34 if bar else (58 if red else 62)
 # Opaque bar dark background and a colored center; transparency elsewhere.
 def setpx(x,y,c):
  i=(y*width+x)*4;px[i:i+4]=bytes(c)
 for y in range(lineH):
  for x in range(width):
   edge=(y<3 or x<3 or y>=lineH-3 or x>=width-3)
   if bar:col=(105,41,44,255) if red else (39,91,111,255)
   else:col=(230,70,70,242) if red else (56,193,249,242)
   if edge:col=(18,19,29,235) if bar else col
   setpx(x,y,col)
 return pack_png(width,height,px)

originalPath=os.environ.get("AM2_ORIGINAL_JAR","").strip()
z=None
if originalPath:
 original=Path(originalPath)
 if not original.is_file():raise RuntimeError("Original JAR missing: "+originalPath)
 expected="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
 if hashlib.sha256(original.read_bytes()).hexdigest()!=expected:
  raise RuntimeError("Wrong original 1.10.2 JAR SHA256")
 z=zipfile.ZipFile(original)
mapping=[("Mana_Bar","cp14_mana_bar",219,219,True,False),
         ("Mana_Level","cp14_mana_level",210,210,False,False),
         ("Fatigue_Bar","cp14_fatigue_bar",219,219,True,True),
         ("Fatigue_Level","cp14_fatigue_level",210,210,False,True)]
manifest={}
assets.mkdir(parents=True,exist_ok=True)
for originalName,target,w,h,bar,red in mapping:
 dest=assets/(target+".png")
 if dest.exists():raise RuntimeError("CP14 HUD sprite duplicate: "+str(dest))
 if z:
  content=z.read("assets/arsmagica2/textures/gui_icons/"+originalName+".png")
  if not content.startswith(b"\x89PNG\r\n\x1a\n"):
   raise RuntimeError("Invalid original PNG "+originalName)
  dimensions=struct.unpack(">II",content[16:24])
  if dimensions!=(w,h):raise RuntimeError("Original HUD PNG dimension drift "+originalName)
  mode="exact_user_1_10_2_original"
 else:
  content=fallback(w,h,bar,red)
  mode="generated_fallback_NOT_1_to_1"
 dest.write_bytes(content)
 manifest[target]={"mode":mode,"bytes":len(content),
                    "sha256":hashlib.sha256(content).hexdigest(),
                    "originalName":originalName+".png",
                    "dimension":[w,h]}
if z:z.close()
(root/"cp14_v270_hud_asset_evidence.json").write_text(
    json.dumps({"checkpoint":"CP14 HUD v2.70",
                "sprites":manifest,
                "serverCapabilityLogicUnchanged":True,
                "alreadyPresentDragAnchorsUnchanged":True,
                "testsExecuted":0},ensure_ascii=False,indent=2)+"\n",
    encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.269")!=1:
 raise RuntimeError("CP14 v2.70 requires v2.69")
p.write_text(s.replace("mod_version=1.5.0-restored.269",
                       "mod_version=1.5.0-restored.270"),encoding="utf-8")
print("CP14 v2.70 original Mana/Fatigue HUD assets "+("verbatim" if z else "fallback")+"; safe bounded fills, draggable HUD stays.")
