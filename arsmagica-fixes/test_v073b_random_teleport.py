#!/usr/bin/env python3
"""Static original RandomTeleport semantics and Forge integration checks."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v073b_random_teleport.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/spell/component/RandomTeleport.java"
s=p.read_text()
assert '                9, SpellPartStats.RANGE' in s
assert 'for (int i=0;i<100;i++)' in s
assert 'EntityTeleportEvent.EnderEntity(living,x,y,z)' in s
assert 'MinecraftForge.EVENT_BUS.post(event)' in s
assert 'if(!safeTeleportTarget(level,entity,x,y,z))' in s
assert 'player.connection.teleport(x,y,z' in s
assert 'entity.teleportTo(x,y,z)' in s
assert 'entity.fallDistance=0' in s
for k in ('!Double.isFinite(x)','getWorldBorder().isWithinBounds(pos)','!level.hasChunkAt(pos)',
          'net.minecraft.tags.FluidTags.LAVA','level.noCollision(entity,moved)',
          'getCollisionShape(level,pos.below()).isEmpty()'):
    assert k in s,k
print("PASS CP2 v0.73b original RandomTeleport + mod event guard + collision/world border validation")
