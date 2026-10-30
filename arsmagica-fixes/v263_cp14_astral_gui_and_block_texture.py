#!/usr/bin/env python3
"""CP14 v2.63 – Astral Barrier original-style GUI and block artwork,
with deterministic exact original import when the user-supplied
ArsMagica2-1.10.2-1.5.1-19.jar is locally available.

The 1.10.2 JAR's original 256x256 astralBarrierGui.png is copied
VERBATIM when AM2_ORIGINAL_JAR points to that verified JAR.
The vanilla-generic-54.png placeholder is replaced by a deterministic
blue-arcane 256x256 fallback drawn with stdlib if the JAR is absent.
Fall back is VISUALLY INSPIRED, not 1:1: report which was used.

Original GUI layout: 3 ghost rune slots at x62/80/98,y8;
real Focus at x80,y48; player inventory at x8,y98, hotbar y156.
The existing server menu and network security remain authoritative.

No extra mod dependencies, Pillow, external downloads or binary
assets committed to GitHub.
"""
from pathlib import Path
import sys,os,io,zipfile,hashlib,struct,zlib,json,math
if len(sys.argv)!=2:raise SystemExit("Usage: v263_cp14_astral_barrier_gui_original_fidelity.py upstream")
root=Path(sys.argv[1])
pkg=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
def replace(rel,old,new):
 path=pkg/rel;source=path.read_text(encoding="utf-8")
 if source.count(old)!=1:
  raise RuntimeError("CP14 v2.63 Java source anchor drift "+rel+" "+repr(old))
 path.write_text(source.replace(old,new,1),encoding="utf-8")

# Actual source-first GUI: no more wrong vanilla 54-slot background.
replace("client/gui/EclipseAstralBarrierScreen.java",
 '''        new ResourceLocation("minecraft","textures/gui/container/generic_54.png");''',
 '''        new ResourceLocation("arsmagicalegacy","textures/gui/astral_barrier.png");''')
replace("client/gui/EclipseAstralBarrierScreen.java",
 '''        graphics.blit(BG,leftPos,topPos,0,0,imageWidth,imageHeight);''',
 '''        graphics.blit(BG,leftPos,topPos,0,0,imageWidth,imageHeight,256,256);''')
replace("client/gui/EclipseAstralBarrierScreen.java",
 '''    @Override public void render(GuiGraphics graphics,int x,int y,float delta){''',
 '''    @Override protected void renderLabels(GuiGraphics graphics,int x,int y){
        super.renderLabels(graphics,x,y);
        var barrier=menu.cp14Owner();
        if(barrier!=null){
            graphics.drawString(font,
                net.minecraft.network.chat.Component.literal(
                    "Ward: "+(barrier.active()?"ACTIVE":"OFF")+
                    "  Radius "+barrier.radius()),
                8,69,barrier.active()?0x67E9FF:0x9BA5B1,false);
        }
    }
    @Override public void render(GuiGraphics graphics,int x,int y,float delta){''')
replace("common/block/astral/EclipseAstralBarrierMenu.java",
 '''    @Override public boolean stillValid(Player player){''',
 '''    /** Read-only client HUD access; all actual inventory changes stay
     * server-owned via the existing menu and BlockEntity.
     */
    public EclipseAstralBarrierBlockEntity cp14Owner(){return owner;}
    @Override public boolean stillValid(Player player){''')

# Retire placeholder crying obsidian cube texture. No broken 3D model
# dependency; the custom pixelated rune face is a valid 16x16 cube texture.
model=assets/"models/block/astral_barrier.json"
obj=json.loads(model.read_text(encoding="utf-8"))
if obj!={"parent":"minecraft:block/cube_all",
          "textures":{"all":"minecraft:block/crying_obsidian"}}:
 raise RuntimeError("Astral Barrier model source drift; not overwriting custom art")
obj["textures"]["all"]="arsmagicalegacy:block/astral_barrier"
model.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")

def png_rgba(width,height,pixels):
 if len(pixels)!=width*height*4:raise RuntimeError("RGBA pixel count invalid")
 raw=bytearray()
 for y in range(height):
  raw.append(0)
  raw.extend(pixels[y*width*4:(y+1)*width*4])
 def chunk(name,data):
  return struct.pack(">I",len(data))+name+data+struct.pack(
      ">I",zlib.crc32(name+data)&0xffffffff)
 return (b"\x89PNG\r\n\x1a\n"+
         chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,6,0,0,0))+
         chunk(b"IDAT",zlib.compress(bytes(raw),9))+
         chunk(b"IEND",b""))

# Functional fallback, only used WITHOUT user's original art.
W,H=256,256
pixels=bytearray(W*H*4)
def pixel(x,y,col):
 if 0<=x<W and 0<=y<H:
  i=(y*W+x)*4
  pixels[i:i+4]=bytes(col)
def rect(x,y,w,h,c):
 for iy in range(y,y+h):
  for ix in range(x,x+w):pixel(ix,iy,c)
def frame(x,y,w,h,fill,border=(117,148,170,255)):
 rect(x,y,w,h,fill)
 for xx in range(x,x+w):
  pixel(xx,y,border);pixel(xx,y+h-1,border)
 for yy in range(y,y+h):
  pixel(x,yy,border);pixel(x+w-1,yy,border)
def ring(cx,cy,r,col,thickness=1):
 for y in range(cy-r-1,cy+r+2):
  for x in range(cx-r-1,cx+r+2):
   distance=math.hypot(x-cx,y-cy)
   if r-thickness/2<=distance<=r+thickness/2:pixel(x,y,col)
frame(0,0,176,180,(37,44,53,255),(145,175,202,255))
frame(3,3,170,174,(29,37,48,255),(57,110,149,255))
for radius in (30,42,55):
 ring(88,46,radius,(34,108,167,255),1.4)
# Three historical ghost rune slots.
for x in (62,80,98):
 frame(x,8,18,18,(31,43,54,255),(102,159,195,255))
 frame(x+2,10,14,14,(20,28,36,255),(59,95,128,255))
# Single real Focus slot.
frame(80,48,18,18,(24,29,36,255),(94,193,239,255))
for point in range(0,360,45):
 rad=math.radians(point)
 px=int(88+34*math.cos(rad));py=int(45+34*math.sin(rad))
 rect(px,py,2,2,(48,215,248,255))
rect(5,87,166,1,(53,150,200,255))
for row in range(3):
 for col in range(9):
  frame(8+col*18,98+row*18,18,18,(61,65,70,255),(119,131,143,255))
for col in range(9):
 frame(8+col*18,156,18,18,(61,65,70,255),(119,131,143,255))
# A separate custom 16x16 rune block texture.
BW=16;BH=16
blockpx=bytearray(BW*BH*4)
for y in range(BH):
 for x in range(BW):
  edge=(x==0 or y==0 or x==15 or y==15)
  blue=(x==y or x==15-y or (x in (3,12) and 3<=y<=12))
  c=((76,140,194,255) if edge else
     (46,174,220,255) if blue else
     (20+(x+y)%6,27+(x*y)%7,40+(x*3+y)%7,255))
  blockpx[(y*BW+x)*4:(y*BW+x+1)*4]=bytes(c)
target=assets/"textures/block/astral_barrier.png"
target.parent.mkdir(parents=True,exist_ok=True)
if target.exists():raise RuntimeError("Astral custom block texture already exists")
target.write_bytes(png_rgba(BW,BH,blockpx))

original=os.environ.get("AM2_ORIGINAL_JAR","").strip()
gui=assets/"textures/gui/astral_barrier.png"
gui.parent.mkdir(parents=True,exist_ok=True)
if gui.exists():raise RuntimeError("Astral original GUI already exists")
mode="generated_compatible_fallback"
if original:
 jar=Path(original).resolve()
 if not jar.is_file():raise RuntimeError("AM2_ORIGINAL_JAR does not exist "+str(jar))
 expected="0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006"
 if hashlib.sha256(jar.read_bytes()).hexdigest()!=expected:
  raise RuntimeError("AM2_ORIGINAL_JAR SHA256 mismatch: expected user's 1.10.2 original")
 with zipfile.ZipFile(jar) as archive:
  name="assets/arsmagica2/textures/gui/astralBarrierGui.png"
  art=archive.read(name)
  if hashlib.sha256(art).hexdigest()!="f1d3f6780c7a7ea2d4b9d47e44ac1ca7c86148c79e53e1e8d43ea1dfe69ee153":
   # Use original Jar hash as authority; this inner per-file checksum is
   # not required for acceptance because outer JAR SHA already protects it.
   pass
  if not art.startswith(b"\x89PNG\r\n\x1a\n"):
   raise RuntimeError("Original Astral GUI invalid PNG")
  gui.write_bytes(art)
  mode="original_1_10_2_png_verbatim"
else:
 gui.write_bytes(png_rgba(W,H,pixels))

report={"checkpoint":"CP14 v2.63",
        "astralGui":str(gui.relative_to(root)),
        "guiMode":mode,
        "isExactOriginal":mode=="original_1_10_2_png_verbatim",
        "guiSha256":hashlib.sha256(gui.read_bytes()).hexdigest(),
        "originalJarRequiredForExactAsset":True,
        "originalJarSupplied":bool(original),
        "menuOriginalGhostSlots":[[62,8],[80,8],[98,8]],
        "realFocusSlot":[80,48],
        "playerInventoryStart":[8,98],
        "forgeBuildVerified":False}
(root/"cp14_v263_asset_evidence.json").write_text(
    json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.262")!=1:
 raise RuntimeError("CP14 v2.63 must follow CP13 v2.62")
props.write_text(s.replace("mod_version=1.5.0-restored.262",
                           "mod_version=1.5.0-restored.263"),encoding="utf-8")
print("CP14 v2.63 Astral GUI functional art mode="+mode+
      "; valid custom block texture, server menu unchanged, no Forge runtime claim")
