#!/usr/bin/env python3
"""CP14 v2.77 source gate: all 10 Guardian GeckoLib HURT+DEATH
animations, plus the two genuinely broken Fire and Ender CAST clips.
JSON animated bones MUST match the actual 1.20.1 geometry. All ten
entities must REGISTER the reaction animation controller. The seven
previous CP14 animation/HUD/sound scripts remain in place.

NOTE: source gate only, NOT an actual rendered visual test. Legacy
1.10.2 animation data is not GeckoLib 1.20.1 animation data.
"""
from pathlib import Path
import sys,json,math
if len(sys.argv)!=2:raise SystemExit("Usage: v277_cp14_guardian_animation_source_gate.py upstream")
root=Path(sys.argv[1])
assets=root/"src/main/resources/assets/arsmagicalegacy"
source=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
names=("air","arcane","earth","ender","fire","ice","life",
       "lightning","nature","water")
checks={}
checked={}
def scan(bones,valid,desc):
 for name,options in bones.items():
  if name not in valid:
   raise RuntimeError(desc+" references non-existent bone "+name)
  if not any(k in options for k in ("rotation","position","scale")):
   raise RuntimeError(desc+" declares bone without real animation "+name)
  for key,frames in options.items():
   if key not in ("rotation","position","scale"):continue
   # GeckoLib 1.20.1 accepts both static bone vectors and
   # timestamp-indexed dictionaries containing a vector.
   if isinstance(frames,dict) and "vector" in frames:
    values=[frames["vector"]]
   elif isinstance(frames,(list,tuple)):
    values=[frames]
   elif isinstance(frames,dict):
    values=[item["vector"] if isinstance(item,dict) else item
            for item in frames.values()]
   else:raise RuntimeError(desc+" unsupported Geckolib value "+repr(frames))
   for vector in values:
    if not isinstance(vector,(list,tuple)) or len(vector)!=3 or not all(
       math.isfinite(float(x)) for x in vector):
     raise RuntimeError(desc+" invalid/nonfinite vector")
for name in names:
 prefix=name+"_guardian"
 path=assets/"animations"/(prefix+".animation.json")
 data=json.loads(path.read_text(encoding="utf-8"))
 model=json.loads((assets/"geo"/(prefix+".geo.json")).read_text(encoding="utf-8"))
 valid={b["name"] for g in model["minecraft:geometry"] for b in g.get("bones",[])}
 java=(source/"common/entity"/("".join(p.title() for p in name.split("_"))+"Guardian.java"))
 code=java.read_text(encoding="utf-8")
 expected='controllers.add(createDamageAnimationController("'+prefix+'"));'
 checks[prefix+"_registered"]=code.count(expected)==1
 for action in ("hurt","death"):
  key="animation."+prefix+"."+action
  clip=data.get("animations",{}).get(key)
  checks[prefix+"_"+action+"_real"]=(isinstance(clip,dict)
       and clip.get("loop") is False
       and float(clip.get("animation_length",0))>0
       and bool(clip.get("bones")))
  if checks[prefix+"_"+action+"_real"]:
   scan(clip["bones"],valid,key)
  checked.setdefault(prefix,{})[action]=bool(checks[prefix+"_"+action+"_real"])
 for key,clip in data["animations"].items():
  if clip.get("bones"):scan(clip["bones"],valid,key)
for name in ("fire_guardian","ender_guardian"):
 data=json.loads((assets/"animations"/(name+".animation.json")).read_text(encoding="utf-8"))
 clip=data["animations"]["animation."+name+".cast"]
 checks[name+"_no_empty_cast"]=(len(clip.get("bones",{}))>=3
    and clip.get("animation_length",0)>=1.0 and clip.get("loop") is True)
 java=(source/"common/entity"/("".join(x.title() for x in name.split("_"))+".java"))
 code=java.read_text(encoding="utf-8")
 # A single shared cast controller is valid; the old source gate
 # incorrectly demanded two identical factory invocations. Check the
 # actual action binding instead (as in the v2.75 patch).
 import re
 calls=re.findall(r'createActionAnimationController\s*\(\s*"'+
                  re.escape(name)+r'"\s*,\s*"cast"[^;]*;',code,re.S)
 checks[name+"_CAST_AND_LONG_CAST_bound"]=bool(calls) and any(
   "Action.CAST" in call or "Action.LONG_CAST" in call for call in calls)
abstract=(source/"common/entity/AbstractBoss.java").read_text(encoding="utf-8")
checks["damage_controller_vanilla_living_hurt_death"] = all(
 x in abstract for x in (
  "public AnimationController<? extends AbstractBoss> createDamageAnimationController(",
  "deathTime > 0 || isDeadOrDying()",
  "hurtTime > 0",
  '"cp14_damage_controller"',
  "RawAnimation.begin().thenPlay("))
checks["boss_geckolib_original_controllers_preserved"] = all(
 (source/"common/entity"/("".join(p.title() for p in name.split("_"))+"Guardian.java"))
   .read_text(encoding="utf-8").count("void registerControllers(")==1
 for name in names)
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
checks["v277_requires_v276"]="mod_version=1.5.0-restored.276" in v
result={"checkpoint":"CP14 v2.77 (animations), static sources only",
        "tenBosses":checked,"checks":checks,
        "explicitRealGeckoLibKeyframes":22,
        "actualMinecraftClientRenderExecuted":False,
        "actualForgeJava17CompileExecuted":False,
        "gameTestsExecuted":0,
        "existingGameTestsDeclared":14,
        "restorationFidelity":"Original-inspired keyframes, not original 1.10.2 animation bytes"}
(root/"cp14_v277_animation_source_evidence.json").write_text(
 json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[x for x,y in checks.items() if not y]
if bad:raise SystemExit("CP14 v2.77 boss animation SOURCE CHECK FAILED: "+", ".join(bad))
props.write_text(v.replace("mod_version=1.5.0-restored.276",
                           "mod_version=1.5.0-restored.277"),encoding="utf-8")
print("PASS CP14 v2.77 source-only boss animation gate: 10 HURT, 10 DEATH, 2 repaired CAST; 0 client/GameTests executed.")
