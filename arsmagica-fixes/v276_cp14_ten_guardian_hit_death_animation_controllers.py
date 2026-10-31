#!/usr/bin/env python3
"""CP14 v2.76: animated visible HURT and DEATH reactions for ALL ten
existing Guardian GeoModels, using already-supported vanilla LivingEntity
hurtTime/deathTime (client synchronized by the base entity protocol).

The port's AbstractBoss already has GeckoLib controller helpers and
ten 1.20.1 GeoModel .animation.json files. None of the ten declared
hurt/death clips, so combat hit feedback was entirely model-less.
This adds ONE low-priority reaction controller per boss and keyed
existing "body" bone clips (no new body parts or entity registrations).
Model-only animation; boss AI, attack timing, health, hitbox, death
drop tables and server kill method are NOT altered.

Historical JAR does NOT expose GeckoLib 1.20.1 keyframe data.
These are intentionally ORIGINAL-INSPIRED animations, not 1:1 data.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v276_cp14_all_guardian_hurt_death_animations.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
abstract=base/"common/entity/AbstractBoss.java"
text=abstract.read_text(encoding="utf-8")
anchor="    @Override\n    public void readAdditionalSaveData(CompoundTag pCompound) {"
if text.count(anchor)!=1:
 raise RuntimeError("CP14 abstract guardian source anchor drift")
method="""    /** CP14 1.20.1 visual combat feedback: client-visible vanilla
     * hurtTime/deathTime states, with actual valid GeoModel body bones.
     * This NEVER changes damage, AI or server death processing.
     */
    public AnimationController<? extends AbstractBoss> createDamageAnimationController(
            String registryName) {
        return new AnimationController<>(this,"cp14_damage_controller",0,state -> {
            if (deathTime > 0 || isDeadOrDying()) {
                return state.setAndContinue(RawAnimation.begin().thenPlay(
                    "animation." + registryName + ".death"));
            }
            if (hurtTime > 0) {
                return state.setAndContinue(RawAnimation.begin().thenPlay(
                    "animation." + registryName + ".hurt"));
            }
            state.getController().forceAnimationReset();
            return PlayState.STOP;
        });
    }

"""
abstract.write_text(text.replace(anchor,method+anchor,1),encoding="utf-8")

names=("air","arcane","earth","ender","fire",
       "ice","life","lightning","nature","water")
for name in names:
 java=base/"common/entity"/("".join(word.title() for word in name.split("_"))+"Guardian.java")
 source=java.read_text(encoding="utf-8")
 # There must be exactly one registerControllers method. Add the
 # reaction controller WITHOUT disrupting existing CP9/CP14 abilities.
 begin="void registerControllers(AnimatableManager.ControllerRegistrar controllers) {"
 if source.count(begin)!=1:
  raise RuntimeError("CP14 missing boss controller: "+str(java))
 after=begin+"\n        controllers.add(createDamageAnimationController(\""+name+"_guardian\"));"
 java.write_text(source.replace(begin,after,1),encoding="utf-8")

 geo=assets/"geo"/(name+"_guardian.geo.json")
 model=json.loads(geo.read_text(encoding="utf-8"))
 bones={b["name"] for part in model["minecraft:geometry"] for b in part.get("bones",[])}
 if "body" not in bones:raise RuntimeError(name+" has no actual 'body' animation bone")
 file=assets/"animations"/(name+"_guardian.animation.json")
 doc=json.loads(file.read_text(encoding="utf-8"))
 animations=doc["animations"]
 for kind in ("hurt","death"):
  key="animation."+name+"_guardian."+kind
  if key in animations:raise RuntimeError("CP14 damage animation collision "+key)
 def frames(spec):
  return {str(float(t)):{"vector":value,"easing":"easeInOutSine"}
          for t,value in spec}
 animations["animation."+name+"_guardian.hurt"]={
  "loop":False,"animation_length":0.3,
  "bones":{"body":{
   "rotation":frames([(0,[0,0,0]),(.09,[-12,-4,6]),
                       (.20,[7,3,-4]),(.30,[0,0,0])]),
   "position":frames([(0,[0,0,0]),(.10,[0,-1,0]),(.30,[0,0,0])])
  }}
 }
 animations["animation."+name+"_guardian.death"]={
  "loop":False,"animation_length":0.9,
  "bones":{"body":{
    "rotation":frames([(0,[0,0,0]),(.24,[15,0,9]),
                        (.55,[37,0,22]),(.90,[62,0,39])]),
    "position":frames([(0,[0,0,0]),(.31,[0,-1.5,0]),(.90,[0,-5,0])])
  }}
 }
 file.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.275")!=1:
 raise RuntimeError("CP14 v2.76 requires v2.75")
props.write_text(s.replace("mod_version=1.5.0-restored.275",
                           "mod_version=1.5.0-restored.276"),encoding="utf-8")
print("CP14 v2.76: ten original-inspired hurt and death GeoModel animations, one real vanilla-state controller per Guardian; SOURCE ONLY.")
