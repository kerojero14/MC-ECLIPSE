#!/usr/bin/env python3
"""v0.58 regression: original special-summon combat and player faction acquisition."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
cow=(src/"common/entity/EclipseHellCow.java").read_text(encoding="utf-8")
chicken=(src/"common/entity/EclipseBattleChicken.java").read_text(encoding="utf-8")
summon=(src/"common/spell/component/Summon.java").read_text(encoding="utf-8")
game=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseSpecialSummonGameTest.java").read_text(encoding="utf-8")
checks=[
("original 5-block distance","distanceToSqr(target)>25d"),
("20 visible ticks","visibleTicks<20"),
("original cooldown","rangedCooldown=35;"),
("original miss chance","? 10 : 43"),
("original ranged magic damage","damageSources().indirectMagic(this,this),2f"),
("original lightning visuals","ParticleTypes.ELECTRIC_SPARK"),
("server-side only","level() instanceof ServerLevel server"),
("protect peaceful/player targets","if (!(target instanceof Monster)) return false;"),
("avoid ally damage","EclipseOriginalSummonManager.OWNER_KEY")
]
for title,marker in checks:
 assert marker in cow, (title,marker)
assert "ArsMagicaAPI.get().getManaHelper()" not in cow, "Original Hell Cow drains zero mana"
assert "Math.min(20f,available)" not in cow
assert "getPersistentData().getBoolean(EclipseOriginalSummonManager.PLAYER_FACTION_KEY)" in chicken
assert "if (!(target instanceof Monster)) return false;" in chicken
assert "damage && type == EntityType.CHICKEN && haste" in summon
assert "damage && type == EntityType.COW && astral" in summon
for title in ["battleChickenSpawnAndStats","hellCowSpawnAndStats"]:
 assert title in game,title
for stat in ["40f","20d","50f","15d","10d"]:
 assert stat in game
assert "@GameTest(template=\"empty\")" in game
# Unlike v0.53.1, friendly summons now proactively TARGET hostile mobs.
for mob in (cow,chicken):
 assert 'new NearestAttackableTargetGoal<>(this,Monster.class,true,' in mob
 assert 'new NearestAttackableTargetGoal<>(this,Player.class,true,' in mob
 assert '&& canAttack(candidate)' in mob
 assert 'candidate -> !getPersistentData().getBoolean(EclipseOriginalSummonManager.PLAYER_FACTION_KEY)' in mob
assert 'public static void playerFactionCombatTargets(GameTestHelper helper)' in game
assert 'chicken.canAttack(player) || cow.canAttack(player)' in game
assert '!chicken.canAttack(hostile) || !cow.canAttack(hostile)' in game
assert game.count('@GameTest(template="empty")')==3
# Earlier v0.56 Forge GameTests must remain in the build.
assert (root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseRestorationGameTests.java").exists()
assert "mod_version=1.5.0-restored.58" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS v0.58 historical Hell Cow combat, friendly monster acquisition, v0.56 tests preserved and 3 new GameTests declared")
