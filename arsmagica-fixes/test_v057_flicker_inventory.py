#!/usr/bin/env python3
from pathlib import Path
import sys
root=Path(sys.argv[1]);s=(root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker/EclipseFlickerExtraOperators.java").read_text()
a=s.index("private static boolean packedEarth(")
b=s.index("private static boolean progeny(",a)
p=s[a:b]
for mark in ("level.getBlockEntity(origin.below())","ForgeCapabilities.ITEM_HANDLER","Direction.UP",
 "BlockPos.betweenClosed(","level.hasChunkAt(at)","old.canBeReplaced()",
 "inventory.extractItem(slot,1,true)","sample.getCount()!=1","instanceof net.minecraft.world.item.BlockItem",
 "level.isUnobstructed(place,at,net.minecraft.world.phys.shapes.CollisionContext.empty())","energy(level,origin,8)","inventory.extractItem(slot,1,false)",
 "level.setBlock(at,place,Block.UPDATE_ALL)","inventory.insertItem(slot,taken,false)",
 "Block.popResource(level,origin.above(),remains)"):
 assert mark in p,mark
assert "Blocks.COARSE_DIRT" not in p
assert "mod_version=1.5.0-restored.57" in (root/"gradle.properties").read_text()
print("PASS v0.57 Packed Earth inventory source, preflight, actual consumption, rollback, no free blocks")
