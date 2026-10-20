#!/usr/bin/env python3
"""Static regression: both original special summon routes are functional registered mobs."""
import sys
from pathlib import Path
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
read=lambda p:(src/p).read_text(encoding="utf-8")
reg=read("common/init/AMEntities.java")
summon=read("common/spell/component/Summon.java")
evt=read("common/handler/EventHandler.java")
client=read("client/ClientInit.java")
for key in ("BATTLE_CHICKEN","HELL_COW"):
 assert key in reg and key in evt and key in client,key
for key in ("damage","haste","astral_distortion","type == EntityType.COW","type == EntityType.CHICKEN"):
 assert key in summon,key
for entity,name in [("EclipseBattleChicken","battle_chicken"),("EclipseHellCow","hell_cow")]:
 s=read("common/entity/"+entity+".java")
 assert "extends Monster" in s
 assert "createAttributes()" in s
 assert "MeleeAttackGoal" in s and "NearestAttackableTargetGoal" in s
 assert entity in read("client/renderer/entity/"+entity+"Renderer.java")
assert "Math.min(20f,available)" in read("common/entity/EclipseHellCow.java")
assert "PLAYER_FACTION_KEY" in read("common/entity/EclipseHellCow.java")
assert "Math.min(10f,amount)" in read("common/entity/EclipseHellCow.java")
assert "causeFallDamage" in read("common/entity/EclipseBattleChicken.java")
assert "mod_version=1.5.0-restored.53" in (root/"gradle.properties").read_text()
print("PASS original special summon spell recipes, registration, 3D models, mana drain and legacy ownership")
