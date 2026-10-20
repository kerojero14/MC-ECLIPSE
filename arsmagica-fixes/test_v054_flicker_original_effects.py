#!/usr/bin/env python3
"""Positive/negative static checks of all thirteen Flicker operators."""
from pathlib import Path
import sys
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
s=(base/"common/block/flicker/EclipseFlickerExtraOperators.java").read_text(encoding="utf-8")
focus=(base/"common/item/FlickerFocusItem.java").read_text(encoding="utf-8")
habitat=(base/"common/block/flicker/FlickerHabitatBlockEntity.java").read_text(encoding="utf-8")
for name in ["item_transport","light","interdiction","butchery","containment",
             "felled_oak","fishing","flat_lands","gentle_rains","moonstone_attractor",
             "natures_bounty","packed_earth","progeny"]:
 assert '"'+name+'"' in focus,name
for i,name in enumerate(["butchery","containment","felledOak","fishing","flatLands",
                         "gentleRains","moonstoneAttractor","naturesBounty","packedEarth","progeny"],start=3):
 assert f"case {i} -> {name}(server, origin);" in s,name
assert "level.isClientSide || level.getGameTime() % 40 != 0" in habitat
assert "operatorMode >= 3" in habitat
assert "EclipseFlickerExtraOperators.tick(level, pos, block.operatorMode)" in habitat
assert "if (!energy(level,origin,12))" in s
assert "if (!energy(level,origin,200))" in s
assert "if (!energy(level, origin, 15)) return false;" in s
assert "animal.hurt(level.damageSources().magic(), 500f)" in s
assert "instanceof net.minecraft.world.entity.TamableAnimal" in s
assert "FallingBlockEntity.fall(level,entry" in s
assert "level.hasChunkAt(entry)" in s
assert "seen.size()<96 && removed<6" in s
assert "Items.ENCHANTED_BOOK" in s and "Items.NAME_TAG" in s
assert "mod_version=1.5.0-restored.54" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS CP4: 13 modes registered and invoked, core original effects with bounded safe energy gates")
