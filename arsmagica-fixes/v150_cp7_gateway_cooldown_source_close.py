#!/usr/bin/env python3
"""CP7 v1.50: final source-pass for Keystone portal cooldown consistency.

Close predictable reactivation/teleport loops and reject a stale same-world
destination with the wrong exact key. Source freeze only: Forge compilation,
GameTests and 2-player Survival acceptance remain required for DONE.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v150_cp7_gateway_cooldown_source_close.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(rel,old,new):
    p=src/rel;s=p.read_text(encoding="utf-8")
    if s.count(old)!=1: raise RuntimeError("CP7 v1.50 drift: "+rel+" / "+repr(old[:90]))
    p.write_text(s.replace(old,new,1),encoding="utf-8")

be="common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java"
# The previous tick decremented cooldown but did not actually prevent an
# immediately reactivated gateway from transporting again.
patch(be,
"""        if(gate.cooldown>0)gate.cooldown--;
        // Rebuild index when a chunk loads after a server restart.""",
"""        if(gate.cooldown>0)gate.cooldown--;
        // Rebuild index when a chunk loads after a server restart.""")
# Patch at the dispatch guard instead of altering registry regeneration.
patch(be,
"""        if(!gate.active || level.getGameTime()%10!=0)return;""",
"""        if(!gate.active || gate.cooldown>0 || level.getGameTime()%10!=0)return;""")
patch(be,
"""                    || !other.active)return;
            LivingEntity entity=occupants.get(0);""",
"""                    || !other.active || other.cooldown>0
                    || other.code!=gate.code)return;
            LivingEntity entity=occupants.get(0);""")
patch(be,
"""              || !other.active || other.code!=gate.code || !validFrame(target,at))
            return;""",
"""              || !other.active || other.cooldown>0
              || other.code!=gate.code || !validFrame(target,at))
            return;""")
patch(be,
"""        gate.cooldown=80;other.cooldown=80;
        // ServerPlayer.teleportTo(ServerLevel, Set<RelativeMovement>, ...)""",
"""        // Do not consume the destination's cooldown before a successful
        // synchronous dimension transfer; a failed transfer is not a use.
        // ServerPlayer.teleportTo(ServerLevel, Set<RelativeMovement>, ...)""")
patch(be,
"""        if(!arrived)return;
        gate.deactivate();other.deactivate();""",
"""        if(!arrived)return;
        gate.cooldown=80;other.cooldown=80;
        gate.deactivate();other.deactivate();""")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.149")!=1:
    raise RuntimeError("CP7 v1.50 follows v1.49")
props.write_text(s.replace("mod_version=1.5.0-restored.149",
                           "mod_version=1.5.0-restored.150"),encoding="utf-8")
print("CP7 v1.50 portal cooldown and exact-code source guards staged; release NOT accepted")
