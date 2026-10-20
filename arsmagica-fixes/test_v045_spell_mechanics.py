#!/usr/bin/env python3
"""CP3/CP5 direct merged-source regression gates for summoning and swapping."""
from pathlib import Path
import sys
if len(sys.argv) != 2:
    raise SystemExit("Usage: test_v045_spell_mechanics.py arsmagica-upstream")
root = Path(sys.argv[1])
base = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
transplace = (base / "common/spell/component/Transplace.java").read_text(encoding="utf-8")
summon = (base / "common/spell/component/Summon.java").read_text(encoding="utf-8")
manager = (base / "common/spell/EclipseOriginalSummonManager.java").read_text(encoding="utf-8")
for marker in (
    'level.getBlockCollisions(moving, box).iterator().hasNext()',
    'player.connection.teleport(destination.x, destination.y, destination.z,',
    'if (victim == caster || victim.isRemoved() || !victim.isAlive()',
    'level != caster.level() || level != victim.level()',
    'safeDestination(level, caster, victimPos)',
    'safeDestination(level, victim, casterPos)',
    'if (level.isClientSide()) return SpellCastResult.SUCCESS',
    'teleport(caster, victimPos);',
    'teleport(victim, casterPos);',
    'level.hasChunkAt(feet)',
    'level.getWorldBorder().isWithinBounds(feet)',
    'FluidTags.LAVA',
    'caster.hasEffect(AMMobEffects.ASTRAL_DISTORTION.get())',
    'entity.fallDistance = 0',
):
    assert marker in transplace, "Transplace lost rule: " + marker
assert transplace.index('safeDestination(level, victim, casterPos)') < transplace.index('teleport(caster, victimPos)')
assert 'caster.teleportTo(targetPos.x()' not in transplace
assert 'target.getEntity().teleportTo(casterPos.x()' not in transplace
assert 'mob.getPersistentData().hasUUID(EclipseOriginalSummonManager.OWNER_KEY)' in summon
for marker in (
    'ally.getPersistentData().getUUID(OWNER_KEY).equals(',
    'defender.getPersistentData().getUUID(OWNER_KEY)',
    'if (mob.getTarget() == owner || (mob.getTarget() != null',
    'ownerId.equals(mob.getTarget().getPersistentData().getUUID(OWNER_KEY))',
    'mob.getPersistentData().getUUID(OWNER_KEY)))',
    'server.getGameTime() + Math.max(20, Math.min(24000, duration))',
    'private static final int MAX_SUMMONS = 3',
):
    assert marker in manager, "Summon faction/lifetime lost rule: " + marker
assert "mod_version=1.5.0-restored.45" in (root / "gradle.properties").read_text(encoding="utf-8")
print("PASS CP3 Summon owner-faction/expiry; CP5 atomic safe Transplace player sync and world checks")
