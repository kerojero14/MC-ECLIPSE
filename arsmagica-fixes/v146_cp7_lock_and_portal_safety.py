#!/usr/bin/env python3
"""CP7 v1.46 – fail-closed Spell-Sealed Door and gateway exit safety.

Applies only after v1.45. Source patch, NOT proof of Forge compilation,
GameTest execution, multiplayer safety, or a playable JAR.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: v146_cp7_lock_and_portal_safety.py arsmagica-upstream")

root = Path(sys.argv[1])
src = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def patch(rel, old, new):
    path = src / rel
    body = path.read_text(encoding="utf-8")
    if body.count(old) != 1:
        raise RuntimeError("CP7 v1.46 source drift in " + rel + ": " + repr(old[:100]))
    path.write_text(body.replace(old, new, 1), encoding="utf-8")

# Even if a mod manipulates the door OPEN blockstate or a chunk restores an
# incorrect state, absence of a live server-owned timer means it is locked.
patch(
    "common/block/keystone/EclipseSpellSealedDoorBlockEntity.java",
    """        if(be.closeAt>=0 && now>=be.closeAt){""",
    """        // Fail closed: an OPEN state without a server-owned countdown
        // must never become a permanently unlocked spell-sealed door.
        if(be.closeAt<0 && level.getBlockState(pos).hasProperty(DoorBlock.OPEN)
           && level.getBlockState(pos).getValue(DoorBlock.OPEN)){
            be.setOpenState(false);
            be.setChanged();
        }
        if(be.closeAt>=0 && now>=be.closeAt){"""
)

# Reject invalid build-height exits in addition to the existing already
# loaded chunk, block-collision and world-border checks. No chunk loads.
patch(
    "common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java",
    """        if(!target.getChunkSource().hasChunk(feet.getX()>>4,feet.getZ()>>4)
          || !target.getWorldBorder().isWithinBounds(feet)""",
    """        if(!target.getChunkSource().hasChunk(feet.getX()>>4,feet.getZ()>>4)
          || !target.isInWorldBounds(feet)
          || !target.isInWorldBounds(feet.above())
          || !target.getWorldBorder().isWithinBounds(feet)"""
)

props = root / "gradle.properties"
body = props.read_text(encoding="utf-8")
old = "mod_version=1.5.0-restored.145"
if body.count(old) != 1:
    raise RuntimeError("CP7 v1.46 must follow v1.45")
props.write_text(body.replace(old, "mod_version=1.5.0-restored.146"), encoding="utf-8")
print("CP7 v1.46 source patch applied. Forge compilation and GameTests NOT executed.")
