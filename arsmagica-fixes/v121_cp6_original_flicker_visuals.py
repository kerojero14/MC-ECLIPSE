#!/usr/bin/env python3
"""CP6 v1.21: restore original Jar sprites + Flicker art and tint model.

Source assets from repo assets/*.b64; no network during build.
Historical animated sprite atlases frame0 only. Runtime remains untested.
"""
from pathlib import Path
import json,base64,hashlib,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v121_cp6_original_flicker_visuals.py arsmagica-upstream")
root=Path(sys.argv[1])
fixes=Path(__file__).resolve().parent
base=root/"src/main/resources/assets/arsmagicalegacy"
art=[
 ("original_flickerjar_bottle_frame0.b64","textures/item/flickerjar_bottle_frame0.png",None),
 ("original_flickerjar_flicker_frame0.b64","textures/item/flickerjar_flicker_frame0.png",None),
 ("original_flicker_mob.b64","textures/entity/flicker.png",
  "c832b2ce5ecb2b1c66b141bbc791c71da77663fb6f37ff31c219ac00a601596b")
]
for name,relative,expected in art:
    raw=base64.b64decode((fixes/"assets"/name).read_text(encoding="ascii"))
    if not raw.startswith(b"\x89PNG\r\n\x1a\n") or (expected and hashlib.sha256(raw).hexdigest()!=expected):
        raise RuntimeError("CP6 original image corrupted: "+name)
    target=base/relative
    if target.exists():raise RuntimeError("CP6 original asset already exists: "+str(target))
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(raw)
model=base/"models/item/flicker_jar.json"
source=json.loads(model.read_text(encoding="utf-8"))
if source.get("textures",{}).get("layer0")!="minecraft:item/glass_bottle":
    raise RuntimeError("Unexpected previous CP6 jar model")
source["textures"]={"layer0":"arsmagicalegacy:item/flickerjar_bottle_frame0"}
source["overrides"]=[{
  "predicate":{"arsmagicalegacy:filled":1.0},
  "model":"arsmagicalegacy:item/flicker_jar_filled"
}]
model.write_text(json.dumps(source,indent=2)+"\n",encoding="utf-8")
filled=base/"models/item/flicker_jar_filled.json"
if filled.exists():raise RuntimeError("Duplicate filled Jar model")
filled.write_text(json.dumps({
 "parent":"minecraft:item/generated",
 "textures":{
  "layer0":"arsmagicalegacy:item/flickerjar_bottle_frame0",
  "layer1":"arsmagicalegacy:item/flickerjar_flicker_frame0"
 }},indent=2)+"\n",encoding="utf-8")
client=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/client/ClientInit.java"
s=client.read_text(encoding="utf-8")
old="        event.enqueueWork(() -> Sheets.addWoodType(AMWoodTypes.WITCHWOOD));"
new=old+"""
        event.enqueueWork(() -> net.minecraft.client.renderer.item.ItemProperties.register(
            AMItems.ECLIPSE_FLICKER_JAR.get(),
            new ResourceLocation("arsmagicalegacy","filled"),
            (stack, level, holder, seed)->
                com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem.isEmptyJar(stack)?0.0F:1.0F));"""
if s.count(old)!=1:raise RuntimeError("CP6 client setup changed")
s=s.replace(old,new,1)
old="    private static void itemColors(RegisterColorHandlersEvent.Item event) {"
new=old+"""
        // Historic Jar sprite: plain glass layer and affinity tint on layer 1.
        event.register((stack,tint)->{
            if(tint!=1)return 0xffffff;
            String affinity=com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem.affinity(stack);
            return switch(affinity){
                case "air"->0xdddddf;
                case "arcane"->0xb935cd;
                case "earth"->0x61330b;
                case "ender"->0x3f043d;
                case "fire"->0xef260b;
                case "ice"->0xd3e8fc;
                case "life"->0x34e122;
                case "lightning"->0xdece19;
                case "nature"->0x228718;
                case "water"->0x0b5cef;
                default->0xffffff;
            };
        }, AMItems.ECLIPSE_FLICKER_JAR.get());"""
if s.count(old)!=1:raise RuntimeError("CP6 client item colors drift")
client.write_text(s.replace(old,new,1),encoding="utf-8")
render=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/client/renderer/entity/EclipseFlickerRenderer.java"
s=render.read_text(encoding="utf-8")
old='new ResourceLocation("minecraft","textures/item/glowstone_dust.png");'
new='new ResourceLocation("arsmagicalegacy","textures/entity/flicker.png");'
if s.count(old)!=1:raise RuntimeError("CP6 renderer texture drift")
s=s.replace(old,new,1)
for before,after in [
 ('quadVertex(consumer,matrix,-.5f,-.5f,0,1,red,green,blue,light);',
  'quadVertex(consumer,matrix,-.5f,-.5f,0,0.5f,red,green,blue,light);'),
 ('quadVertex(consumer,matrix,.5f,-.5f,1,1,red,green,blue,light);',
  'quadVertex(consumer,matrix,.5f,-.5f,0.25f,0.5f,red,green,blue,light);'),
 ('quadVertex(consumer,matrix,.5f,.5f,1,0,red,green,blue,light);',
  'quadVertex(consumer,matrix,.5f,.5f,0.25f,0,red,green,blue,light);')
]:
    if s.count(before)!=1:raise RuntimeError("CP6 renderer vertex drift")
    s=s.replace(before,after,1)
render.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.120")!=1:raise RuntimeError("CP6 v1.21 follows v1.20")
props.write_text(v.replace("mod_version=1.5.0-restored.120",
                           "mod_version=1.5.0-restored.121"),encoding="utf-8")
print("CP6 v1.21 original Flicker + Jar art installed with filled property and affinity tint; Forge untested")
