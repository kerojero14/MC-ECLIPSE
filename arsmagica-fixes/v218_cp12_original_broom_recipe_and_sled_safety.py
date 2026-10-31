#!/usr/bin/env python3
"""CP12 v2.18 – historical broom recipe, inventory and ride safety pass.

Mithion ItemsCommonProxy uses EXACT:
  " S "
  "ASA"
  " H "
 S=stickWood, A=arcaneAsh, H=hay_block
Forge 1.20.1 uses actual registered arcane ash and Minecraft stick.
No recipe for AIR_SLED: original rarity depends on Air Guardian.

Also prevent Air Sled from dying via generic combat/item duplication;
a living hoverball is an unbreakable mount in the original public
EntityAirSled.attackEntityFrom() returning false.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v218_cp12_original_broom_recipe_and_sled_safety.py upstream")
root=Path(sys.argv[1])
path=root/"src/main/generated/data/arsmagicalegacy/recipes/magic_broom.json"
path.parent.mkdir(parents=True,exist_ok=True)
if path.exists():raise RuntimeError("CP12 magic broom recipe already exists")
path.write_text(json.dumps({
 "type":"minecraft:crafting_shaped",
 "pattern":[" S ","ASA"," H "],
 "key":{
   "S":{"item":"minecraft:stick"},
   "A":{"item":"arsmagicalegacy:arcane_ash"},
   "H":{"item":"minecraft:hay_block"}},
 "result":{"item":"arsmagicalegacy:magic_broom","count":1}
},indent=2)+"\n",encoding="utf-8")
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/entity/EclipseAirSled.java"
s=p.read_text(encoding="utf-8")
before="""    @Override protected void checkFallDamage(double y,boolean onGround,"""
after="""    // Original EntityAirSled cannot be destroyed by ordinary attack
    // damage; retrieve via sneak + right click. No free duplicate drops
    // when a hostile entity damages the mount.
    @Override public boolean hurt(net.minecraft.world.damagesource.DamageSource source,
                                  float damage){
        return false;
    }
    @Override protected void checkFallDamage(double y,boolean onGround,"""
if s.count(before)!=1:raise RuntimeError("CP12 Air Sled attack immunity anchor drift")
p.write_text(s.replace(before,after,1),encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.217")!=1:raise RuntimeError("CP12 v2.18 requires v2.17")
p.write_text(s.replace("mod_version=1.5.0-restored.217","mod_version=1.5.0-restored.218"),encoding="utf-8")
print("CP12 v2.18 real original broom 3x3 Survival craft + invulnerable original Air Sled; no Forge build")
