#!/usr/bin/env python3
"""Source contract: player factions cannot attack neutral victims or players."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v052_summon_player_faction.py arsmagica-upstream")
root=Path(sys.argv[1])
s=(root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/spell/EclipseOriginalSummonManager.java").read_text(encoding="utf-8")
for marker in [
    'PLAYER_FACTION_KEY = "arsmagicalegacy:summon_player_faction"',
    "mob.getPersistentData().putBoolean(PLAYER_FACTION_KEY,",
    "caster instanceof net.minecraft.world.entity.player.Player",
    "owner instanceof net.minecraft.world.entity.player.Player",
    "mob.getPersistentData().getBoolean(PLAYER_FACTION_KEY)",
    "&& !(mob.getTarget() instanceof Monster)",
    "mob.setTarget(null)",
    "attacker instanceof Mob summon",
    "summon.getPersistentData().hasUUID(OWNER_KEY)",
    "summon.getPersistentData().getBoolean(PLAYER_FACTION_KEY)",
    "&& !(event.getEntity() instanceof Monster)",
    "event.setCanceled(true);",
    "mob.getPersistentData().putUUID(OWNER_KEY, caster.getUUID())",
    "for (ServerLevel dimension : server.getServer().getAllLevels())",
]:
    assert marker in s,marker
assert "mod_version=1.5.0-restored.52" in (root/"gradle.properties").read_text(encoding="utf-8")
assert s.count('PLAYER_FACTION_KEY = "arsmagicalegacy:summon_player_faction"')==1
print("PASS v0.52 CP3: player summoned mobs target only monsters, friendly-fire veto and legacy migration")
