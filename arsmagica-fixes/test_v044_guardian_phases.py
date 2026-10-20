#!/usr/bin/env python3
"""Static v0.44 regressions: ten original bosses retained, unique phase specials."""
import sys
from pathlib import Path
if len(sys.argv) != 2:
    raise SystemExit("Usage: test_v044_guardian_phases.py arsmagica-upstream")
root = Path(sys.argv[1])
base = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
boss = (base / "common/entity/AbstractBoss.java").read_text(encoding="utf-8")
phase = (base / "common/entity/ArsMagicaGuardianPhases.java").read_text(encoding="utf-8")
altar = (base / "common/block/altar/AltarCoreBlock.java").read_text(encoding="utf-8")

assert "ArsMagicaGuardianPhases.tick(this);" in boss
assert boss.count("ticksInAction++") == 1
assert "goalSelector.addGoal(0, new DispelGoal<>(this))" in boss
assert "bossEvent.setProgress(getHealth() / getMaxHealth())" in boss
for name in ("Air", "Water", "Fire", "Earth", "Ice", "Lightning", "Nature", "Life", "Arcane", "Ender"):
    assert "boss instanceof " + name + "Guardian" in phase, name
for variant in (
    'case "air"', 'case "water"', 'case "fire"', 'case "earth"',
    'case "ice"', 'case "lightning"', 'case "nature"', 'case "life"',
    'case "arcane"', 'case "ender"',
):
    assert phase.count(variant) == 1, variant
for needle in (
    "boss.getHealth() <= boss.getMaxHealth() * 0.5f",
    "if (!phaseTwo) return",
    "if (!(boss.level() instanceof ServerLevel server)",
    "player.isAlive() && !player.isSpectator()",
    "!player.isCreative()",
    "data.putBoolean(PHASE, true)",
    "data.putLong(WINDUP, now + 24)",
    "data.getInt(SEQUENCE)",
    "sequence % 2 == 1",
    "server.sendParticles(ParticleTypes.ENCHANT",
    "boss.heal(Math.min(drained",
    "bolt.setVisualOnly(true)",
    "level.noCollision(boss, boss.getBoundingBox().move(",
):
    assert needle in phase, needle
assert phase.index("if (!phaseTwo) return") < phase.index("cast(server, boss")
assert "level.destroyBlock(" not in phase and "setBlock(" not in phase
assert "getEntitiesOfClass(ServerPlayer.class" in phase

for needle in (
    "public InteractionResult use(BlockState state, Level level, BlockPos pos,",
    "if (!state.getValue(FORMED))",
    "altar.getBook().isEmpty()",
    "altar.isLeverActive()",
    "altar.hasEnoughPower()",
    "Queue<ISpellIngredient> recipe = altar.getRecipe()",
    "recipe.peek()",
    "next.getTooltip().get(0)",
    "next.getCount()",
    "player.displayClientMessage(feedback, !detailed)",
):
    assert needle in altar, needle
assert "mod_version=1.5.0-restored.44" in (root / "gradle.properties").read_text(encoding="utf-8")
print("PASS v0.44: ten second-phase Guardian patterns / twenty variations / altar live recipe UI")
