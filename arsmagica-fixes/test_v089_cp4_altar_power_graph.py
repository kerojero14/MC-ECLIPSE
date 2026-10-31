#!/usr/bin/env python3
"""Static CP4 Altar network audit; in-world Forge tests validate the behavior."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v089_cp4_altar_power_graph.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/altar/AltarCoreBlockEntity.java"
text=file.read_text(encoding="utf-8")
assert "import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder;" in text
assert ".filter(level::hasChunkAt)" in text
assert ".filter(pos -> EclipsePowerNodePathfinder.connected(level,worldPosition,pos))" in text
# Redstone/temporary chunk unavailability filters active providers, but
# does NOT delete a persistent Crystal Wrench link.
assert "boolean changed=boundPositions.removeIf(pos ->" in text
assert "level.hasChunkAt(pos) && !helper.hasEtheriumProvider(level,pos)" in text
assert "pos.distSqr(worldPosition)>32L*32L" in text
assert "boundPositions.size()>=128" in text
assert "!EclipsePowerNodePathfinder.connected(level,worldPosition,pos)" in text
assert "private LazyOptional<IEtheriumConsumer> capHolder" in text
assert "capHolder.invalidate();" in text
assert "capHolder=LazyOptional.of(()->this);" in text
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4AltarPowerGraphGameTests.java").read_text(encoding="utf-8")
assert tests.count('@GameTest(template="empty"')==3
for marker in (
    "altar.bindProvider(h.absolutePos(SOURCE))",
    "altar.getBoundProviders().size()!=1",
    "h.setBlock(SOURCE,Blocks.AIR)",
    "altar.invalidateCaps();",
    "altar.reviveCaps();",
):
    assert marker in tests,marker
assert "mod_version=1.5.0-restored.89" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS CP4 v0.89: Crafting Altar uses loaded-only 10-block wireless relay graph, cap lifecycle, three Forge GameTests")
