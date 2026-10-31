#!/usr/bin/env python3
"""CP6 v1.17: real NBT-based captured jar visual + Creative discoverability.
Original user 1.10.2 first-frame bottle and Flicker overlay remain pixel-identical.
"""
from pathlib import Path
import json
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v117_cp6_filled_jar_visual_creative.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
client=base/"client/EclipseFlickerHabitatClientRegistration.java"
creative=base/"common/init/EclipseOriginalCreativeVisibility.java"
models=root/"src/main/resources/assets/arsmagicalegacy/models/item"
def unique(path,old,new):
    value=path.read_text(encoding="utf-8")
    if value.count(old)!=1:raise RuntimeError("v1.17 drift "+str(path)+" anchor count="+str(value.count(old)))
    path.write_text(value.replace(old,new,1),encoding="utf-8")

unique(client,
"""        event.enqueueWork(()->MenuScreens.register(
            AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),EclipseFlickerHabitatScreen::new));""",
"""        event.enqueueWork(()->{
            MenuScreens.register(
                AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),EclipseFlickerHabitatScreen::new);
            net.minecraft.client.renderer.item.ItemProperties.register(
                com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems.FLICKER_JAR.get(),
                new net.minecraft.resources.ResourceLocation("arsmagicalegacy","filled"),
                (stack,level,entity,seed)->com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem.isFilled(stack)?1.0f:0.0f);
        });""")
unique(creative,
"""            event.accept(AMItems.MONSTER_FOCUS);
""",
"""            event.accept(AMItems.MONSTER_FOCUS);
            event.accept(AMItems.FLICKER_FOCUS);
            event.accept(AMItems.FLICKER_JAR);
""")
unique(creative,
"""            event.accept(AMItems.ESSENCE_CONDUIT);
""",
"""            event.accept(AMItems.ESSENCE_CONDUIT);
            event.accept(AMItems.FLICKER_HABITAT);
            event.accept(AMItems.FLICKER_LURE);
""")

f=models/"flicker_jar.json"
if not f.exists():raise RuntimeError("Expected v1.15 empty jar model")
data=json.loads(f.read_text(encoding="utf-8"))
if data.get("parent")!="minecraft:item/generated" or "overrides" in data:
    raise RuntimeError("Unexpected existing Flicker Jar model")
data["overrides"]=[{"predicate":{"arsmagicalegacy:filled":1},
                    "model":"arsmagicalegacy:item/flicker_jar_filled"}]
f.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
filled=models/"flicker_jar_filled.json"
if filled.exists():raise RuntimeError("Cannot overwrite jar filled model")
filled.write_text(json.dumps({"parent":"minecraft:item/generated",
    "textures":{"layer0":"arsmagicalegacy:item/flicker_jar",
                "layer1":"arsmagicalegacy:item/flicker_jar_captured_overlay"}},indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
version=props.read_text(encoding="utf-8")
if version.count("mod_version=1.5.0-restored.116")!=1:
    raise RuntimeError("CP6 v1.17 requires v1.16")
props.write_text(version.replace("mod_version=1.5.0-restored.116","mod_version=1.5.0-restored.117"),encoding="utf-8")
print("CP6 v1.17: NBT filled/empty jar render distinction using original captured Flicker frame, Creative includes all four Flicker items")
