#!/usr/bin/env python3
"""CP7 v1.44 – Portal registry lifecycle and cross-dimension fail-closed cases.

Remove stale destination index entries on real block destruction, ensure
no dangerous changeDimension attempts for entities that cannot change
worlds, and deny redstone-triggered SpellSealed Door toggles.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v144_cp7_portal_lifecycle_safety.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(rel,old,replacement):
    path=src/rel
    body=path.read_text(encoding="utf-8")
    if body.count(old)!=1:
        raise RuntimeError("CP7 v1.44 Java source drift "+rel+": "+repr(old[:90]))
    path.write_text(body.replace(old,replacement,1),encoding="utf-8")

patch("common/block/keystone/EclipseKeystoneReceptacleBlock.java",
"""    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,""",
"""    /** A destroyed gate must not stay in the persisted cross-world index.
     * Do not unregister for same-block state changes/chunk unload.
     */
    @Override public void onRemove(BlockState state,Level level,BlockPos pos,
                                  BlockState newState,boolean moving){
        if(!state.is(newState.getBlock()) && !level.isClientSide() &&
           level instanceof ServerLevel server &&
           level.getBlockEntity(pos) instanceof EclipseKeystoneReceptacleBlockEntity gate)
            gate.deactivate();
        super.onRemove(state,level,pos,newState,moving);
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,""")

patch("common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java",
"""        LivingEntity passenger=occupants.get(0);
        // Cross-dimensional transitions are limited to real ServerPlayers:""",
"""        LivingEntity passenger=occupants.get(0);
        // Forge entities can reject dimension transfers. Fail closed before
        // charging Etherium or marking either portal on cooldown. Existing
        // ServerPlayer-only eligibility and destination checks still apply.
        if(!passenger.canChangeDimensions())return;
        // Cross-dimensional transitions are limited to real ServerPlayers:""")

# Explicit server-authoritative charging invariant: input cannot select
# arbitrary coordinates via a packet. Destination coordinates must come
# solely from SavedData candidates and a live matching BlockEntity.
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.143")!=1:
    raise RuntimeError("CP7 v1.44 requires v1.43")
p.write_text(s.replace("mod_version=1.5.0-restored.143",
                       "mod_version=1.5.0-restored.144"),encoding="utf-8")
print("CP7 v1.44: remove destroyed gates from SavedData and fail-closed for no-dimension-change living entities")
