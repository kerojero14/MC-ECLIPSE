#!/usr/bin/env python3
"""CP14 v2.75: correct TWO empty casting animations in the 1.20.1
Forge upstream. Fire Guardian and Ender Guardian already register
Action.CAST / LONG_CAST GeckoLib controllers, but their 'cast'
animations are empty JSON ({loop:true}) and move no model bones.

This patch supplies real one-and-a-half-second keyframes for existing
head, arm, wing and body bones, validated against each actual geo.json.
No new mobs, no altered boss attacks, no fictitious original keyframes:
the 1.10.2 JAR does not contain GeckoLib-format cast clips.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v275_cp14_fire_ender_real_cast_animations.py upstream")
root=Path(sys.argv[1])
assets=root/"src/main/resources/assets/arsmagicalegacy"
def keys(points):
 return {str(float(t)):{"vector":v,"easing":"easeInOutSine"}
         for t,v in points}
zero=[0,0,0]
fire={
 "right_arm":{"rotation":keys([(0,zero),(.20,[-15,0,-12]),
   (.52,[-62,-16,-32]),(.82,[-70,-12,-36]),(1.18,[-28,-4,-18]),(1.5,zero)])},
 "left_arm":{"rotation":keys([(0,zero),(.20,[-15,0,12]),
   (.52,[-62,16,32]),(.82,[-70,12,36]),(1.18,[-28,4,18]),(1.5,zero)])},
 "body":{"rotation":keys([(0,zero),(.45,[0,-9,0]),(.92,[0,9,0]),(1.5,zero)])},
 "head":{"rotation":keys([(0,zero),(.50,[12,0,0]),(1.1,[-10,0,0]),(1.5,zero)])}
}
ender={
 "right_arm":{"rotation":keys([(0,zero),(.27,[-25,12,-18]),
   (.66,[-73,15,-35]),(.99,[-52,15,-26]),(1.5,zero)])},
 "left_arm":{"rotation":keys([(0,zero),(.27,[-25,-12,18]),
   (.66,[-73,-15,35]),(.99,[-52,-15,26]),(1.5,zero)])},
 "right_outer_wing":{"rotation":keys([(0,zero),(.46,[0,11,-24]),
   (.92,[0,17,-39]),(1.5,zero)])},
 "left_outer_wing":{"rotation":keys([(0,zero),(.46,[0,-11,24]),
   (.92,[0,-17,39]),(1.5,zero)])},
 "head":{"rotation":keys([(0,zero),(.60,[9,0,0]),(1.5,zero)])}
}
for name,work in (("fire_guardian",fire),("ender_guardian",ender)):
 p=assets/"animations"/(name+".animation.json")
 data=json.loads(p.read_text(encoding="utf-8"))
 key="animation."+name+".cast"
 previous=data["animations"].get(key)
 if previous is None or previous.get("bones"):
  raise RuntimeError("CP14 v275 empty cast clip baseline changed "+name)
 model=json.loads((assets/"geo"/(name+".geo.json")).read_text(encoding="utf-8"))
 valid={bone["name"] for modelPart in model["minecraft:geometry"]
        for bone in modelPart.get("bones",[])}
 if not set(work).issubset(valid):
  raise RuntimeError(name+" cast animation uses missing geo bones "+
     repr(set(work)-valid))
 data["animations"][key]={
  "loop":True,
  "animation_length":1.5,
  "bones":work
 }
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 # Existing Action.CAST and LONG_CAST controllers reference exactly
 # animation.fire_guardian.cast / animation.ender_guardian.cast.
 java=(root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity"/
       ("".join(x.title() for x in name.split("_"))+".java"))
 body=java.read_text(encoding="utf-8")
 # Both actions may share one cast controller in restored upstream.
 # Validate actual CAST/LONG_CAST references instead of requiring two
 # identical factory invocations (which would be a brittle implementation detail).
 import re
 calls=re.findall(r'createActionAnimationController\s*\(\s*"'+
                  re.escape(name)+r'"\s*,\s*"cast"[^;]*;',body,re.S)
 if not calls:
  raise RuntimeError(name+" has no matching cast animation controller")
 if not any("Action.CAST" in call or "Action.LONG_CAST" in call
            for call in calls):
  raise RuntimeError(name+" cast controller is not bound to casting actions")
 print("CP14 verified cast animation controller:",name,
       "matching declarations",len(calls))
props=root/"gradle.properties";version=props.read_text(encoding="utf-8")
if version.count("mod_version=1.5.0-restored.274")!=1:
 raise RuntimeError("CP14 v2.75 requires v2.74")
props.write_text(version.replace("mod_version=1.5.0-restored.274",
                                 "mod_version=1.5.0-restored.275"),encoding="utf-8")
print("CP14 v2.75: Fire/Ender Guardian CAST and LONG_CAST now drive genuine existing-geometry keyframes; source only.")
