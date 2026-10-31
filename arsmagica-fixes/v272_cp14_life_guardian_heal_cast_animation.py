#!/usr/bin/env python3
"""CP14 v2.72: real animated healing/casting for Life Guardian.

Upstream 1.20.1 LifeGuardian had only one base spinning animation
controller; the healing action (HealGoal -> AbstractBoss Action.CAST)
did NOT have any action animation. Restore a visible casting pose
using ONLY confirmed EXISTING GeckoLib Life Guardian model bones:
body, circles, circle_north/east/south/west.

No invented 3D bones or placeholder hitbox changes; no server AI
or damage/health balance change. Exact 1.10.2 animations are not
encoded in the historical JAR, thus this is original-INSPIRED,
not an unverified 1:1 animation claim.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v272_cp14_life_guardian_healing_animation.py upstream")
root=Path(sys.argv[1]);base=root/"src/main"
p=base/"java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity/LifeGuardian.java"
s=p.read_text(encoding="utf-8")
a='''        controllers.add(createBaseAnimationController("life_guardian"));'''
b='''        controllers.add(
            createBaseAnimationController("life_guardian"),
            // CP14 original-inspired spell animation. HealGoal sets CAST,
            // which previously had NO animation controller on LifeGuardian.
            createActionAnimationController("life_guardian", "cast", Action.CAST)
        );'''
if s.count(a)!=1:raise RuntimeError("CP14 Life Guardian animation controller anchor drift")
p.write_text(s.replace(a,b,1),encoding="utf-8")

p=base/"resources/assets/arsmagicalegacy/animations/life_guardian.animation.json"
doc=json.loads(p.read_text(encoding="utf-8"))
if "animation.life_guardian.cast" in doc["animations"]:
 raise RuntimeError("Life Guardian cast animation already registered")
if list(doc["animations"])!=["animation.life_guardian.base"]:
 raise RuntimeError("CP14 expected exactly original baseline Life Guardian base clip")
bones={
 "body":{
   "scale":{"0.0":[1,1,1],"0.2":[1.10,1.07,1.10],
             "0.55":[1.15,1.12,1.15],"1.0":[1,1,1]},
   "position":{"0.0":[0,0,0],"0.35":[0,2.5,0],
               "0.72":[0,1.2,0],"1.0":[0,0,0]}},
 "circle_north":{"rotation":{"0.0":[0,0,0], "0.5":[0,0,110],"1.0":[0,0,0]}},
 "circle_east":{"rotation":{"0.0":[0,0,0], "0.5":[110,0,0],"1.0":[0,0,0]}},
 "circle_south":{"rotation":{"0.0":[0,0,0], "0.5":[0,0,-110],"1.0":[0,0,0]}},
 "circle_west":{"rotation":{"0.0":[0,0,0], "0.5":[-110,0,0],"1.0":[0,0,0]}}
}
model=base/"resources/assets/arsmagicalegacy/geo/life_guardian.geo.json"
geometry=json.loads(model.read_text(encoding="utf-8"))["minecraft:geometry"][0]
actual={bone["name"] for bone in geometry["bones"]}
if not set(bones).issubset(actual):
 raise RuntimeError("CP14 Life Guardian cast animation targets nonexistent geometry bones")
doc["animations"]["animation.life_guardian.cast"]={
 "animation_length":1.0,
 "loop":False,
 "bones":bones}
p.write_text(json.dumps(doc,indent=2)+"\n",encoding="utf-8")
# The official existing Life Guardian HEAL sound event fires in HealGoal,
# and this new clip is tied to the already-existing CAST action.
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.271")!=1:
 raise RuntimeError("v2.72 follows v2.71")
p.write_text(s.replace("mod_version=1.5.0-restored.271",
                       "mod_version=1.5.0-restored.272"),encoding="utf-8")
print("CP14 v2.72: Life Guardian real CAST/Heal GeckoLib pose tied to boss Action.CAST; source only, no real client animation run")
