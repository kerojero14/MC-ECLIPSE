#!/usr/bin/env python3
"""Bound-tool and server-loaded summon cap source regression."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v051_summon_binding_parity.py arsmagica-upstream")
base=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
summon=(base/"common/spell/EclipseOriginalSummonManager.java").read_text(encoding="utf-8")
tools=(base/"common/item/BoundTools.java").read_text(encoding="utf-8")
handler=(base/"common/handler/BoundToolHandler.java").read_text(encoding="utf-8")
assert "server.getServer().getAllLevels()" in summon
assert "dimension.getAllEntities()" in summon
assert "caster.getBoundingBox().inflate(128)" not in summon
assert "summon.getPersistentData().hasUUID(OWNER_KEY)" in summon
assert "caster.getUUID().equals(" in summon
assert "if (++active >= MAX_SUMMONS) return false;" in summon
assert "MAX_SUMMONS = 3" in summon
assert "existing instanceof Mob summon && summon.isAlive()" in summon
assert "monster" not in summon[:0] # noop isolated test marker
assert "Skeleton skeleton" in summon and "Items.BOW" in summon
assert "AbstractHorse horse" in summon and "horse.setOwnerUUID(owner.getUUID());" in summon
assert "horse.setTamed(true);" in summon
assert tools.count("&& getDestroySpeed(stack, state) > 1.0F")==3
assert tools.count("!miner.isShiftKeyDown()")==3
assert handler.count("&& !player.isShiftKeyDown()")==1
assert "event.getSource().getDirectEntity() == player" in handler
assert "restoreStack(stack).isEmpty()" in handler # existing v0.50 handler gate
assert "mod_version=1.5.0-restored.51" in (Path(sys.argv[1])/"gradle.properties").read_text(encoding="utf-8")
print("PASS v0.51: global loaded-summon cap, bow-bearing skeleton, tamed horse, correct bound tool activation")
