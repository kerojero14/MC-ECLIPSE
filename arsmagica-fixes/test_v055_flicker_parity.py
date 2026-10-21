#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1]);b=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
src=(b/"common/block/flicker/EclipseFlickerExtraOperators.java").read_text()
focus=(b/"common/item/FlickerFocusItem.java").read_text()
habitat=(b/"common/block/flicker/FlickerHabitatBlockEntity.java").read_text()
modes=("item_transport","light","interdiction","butchery","containment",
       "felled_oak","fishing","flat_lands","gentle_rains",
       "moonstone_attractor","natures_bounty","packed_earth","progeny")
for name in modes:
 assert '"'+name+'"' in focus,name
for i in range(3,13):
 assert f"case {i} ->" in src,i
assert "EclipseFlickerExtraOperators.tick(" in habitat
assert "mode" in src
assert "level.getGameTime() % 600 != 0" in src
assert "if (count<=2) continue;" in src
assert "a.hurt(level.damageSources().magic(),500f);" in src
assert "level.getGameTime()%2000!=0 || !level.hasNeighborSignal(origin)" in src
assert "dy=-2;dy<=-1;dy++" in src
assert "level.hasChunkAt(at)" in src and "FluidTags.WATER" in src
assert "if (!energy(level,origin,24))" in src
assert "level.getGameTime()%2000!=0" in src
assert "a.getType()!=b.getType()" in src and "a.canMate(b)" in src
assert "animals.size()>=12" in src
assert src.count("private static boolean energy(")==1
assert "mod_version=1.5.0-restored.55" in (root/"gradle.properties").read_text()
print("PASS CP4 13 modes, historical butchery/fishing/progeny safety, tick timing and energy")
