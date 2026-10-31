#!/usr/bin/env python3
"""CP7 v1.48 – per-caster Spell-Sealed sequence + loaded/safe same-dimension
gateway destinations + stale-gateway index cleanup without a BlockEntity.

Append after v1.47. This stages source edits only; does not compile Java,
run GameTests, create a release JAR, or claim Survival verification.
"""
from pathlib import Path
import sys

if len(sys.argv)!=2:
    raise SystemExit("Usage: v148_cp7_caster_and_gateway_lifecycle.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def patch(rel,old,new):
    p=src/rel
    s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:
        raise RuntimeError("CP7 v1.48 source anchor drift: "+rel+" / "+repr(old[:100]))
    p.write_text(s.replace(old,new,1),encoding="utf-8")

be="common/block/keystone/EclipseSpellSealedDoorBlockEntity.java"
listener="common/block/keystone/EclipseSpellSealedDoorSpellListener.java"
portal="common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java"
portal_block="common/block/keystone/EclipseKeystoneReceptacleBlock.java"

patch(be,
"""    private long lastApplied=-1L;
    private long closeAt=-1L;""",
"""    private long lastApplied=-1L;
    // Server-only transient state: never persisted across reloads.
    private java.util.UUID pendingCaster;
    private long closeAt=-1L;""")
patch(be,
"""        applied.clear();lastApplied=-1L;
        ItemStack stack=contents.getStackInSlot(3);""",
"""        applied.clear();lastApplied=-1L;pendingCaster=null;
        ItemStack stack=contents.getStackInSlot(3);""")

# Retain the two-argument entry point ONLY for existing Forge GameTests.
# Actual Forge SpellEvent listener now supplies the real caster UUID.
patch(be,
"""    public boolean acceptComponent(ResourceLocation id,long now){
        if(id==null || spellKey.isEmpty() || level==null || level.isClientSide
            || !level.hasChunkAt(worldPosition) || now<0)return false;
        if(lastApplied<0 || now-lastApplied>WINDOW_TICKS || now<lastApplied)
            applied.clear();
        lastApplied=now;
        // A wrong or overflowing component resets the chain, but may
        // also start a new chain when it matches the first component.
        int at=applied.size();
        if(at>=spellKey.size() || !spellKey.get(at).equals(id)){
            applied.clear();
            if(!spellKey.get(0).equals(id))return false;
        }
        applied.add(id);
        if(applied.size()!=spellKey.size())return false;
        applied.clear();lastApplied=-1L;
        closeAt=now+OPEN_TICKS;
        setOpenState(true);
        setChanged();
        return true;
    }""",
"""    /** Legacy two-argument call retained for source-defined GameTests;
     * genuine SpellEvent handling always uses the caster-aware overload.
     */
    @Deprecated
    public boolean acceptComponent(ResourceLocation id,long now){
        return acceptComponent(id,now,new java.util.UUID(0L,0L));
    }
    public boolean acceptComponent(ResourceLocation id,long now,java.util.UUID caster){
        if(id==null || caster==null || spellKey.isEmpty() || level==null
           || level.isClientSide || !level.hasChunkAt(worldPosition)
           || now<0)return false;
        // Multiple players cannot combine parts of different casts to
        // satisfy a single Spell-Sealed Door sequence.
        if(lastApplied<0 || now-lastApplied>WINDOW_TICKS || now<lastApplied
           || !caster.equals(pendingCaster)){
            applied.clear();
            pendingCaster=caster;
        }
        lastApplied=now;
        int at=applied.size();
        if(at>=spellKey.size() || !spellKey.get(at).equals(id)){
            applied.clear();
            if(!spellKey.get(0).equals(id)){
                lastApplied=-1L;pendingCaster=null;
                return false;
            }
        }
        applied.add(id);
        if(applied.size()!=spellKey.size())return false;
        applied.clear();lastApplied=-1L;pendingCaster=null;
        closeAt=now+OPEN_TICKS;
        setOpenState(true);
        setChanged();
        return true;
    }""")

patch(be,
"""            be.applied.clear();be.lastApplied=-1L;
        }
        // Fail closed: an OPEN state""",
"""            be.applied.clear();be.lastApplied=-1L;be.pendingCaster=null;
        }
        // Fail closed: an OPEN state""")
patch(be,
"""            be.applied.clear();be.lastApplied=-1L;
            be.setOpenState(false);be.setChanged();""",
"""            be.applied.clear();be.lastApplied=-1L;be.pendingCaster=null;
            be.setOpenState(false);be.setChanged();""")
patch(be,
"""            closeAt=-1L;applied.clear();lastApplied=-1L;
            setOpenState(false);""",
"""            closeAt=-1L;applied.clear();lastApplied=-1L;pendingCaster=null;
            setOpenState(false);""")
patch(be,
"""        applied.clear();lastApplied=-1L;closeAt=-1L;
    }
}""",
"""        applied.clear();lastApplied=-1L;pendingCaster=null;closeAt=-1L;
    }
}""")
patch(listener,
"""            be.acceptComponent(event.getComponent().getId(),world.getGameTime());""",
"""            be.acceptComponent(event.getComponent().getId(),world.getGameTime(),
                event.getEntity().getUUID());""")

# The historical intra-dimension path must also avoid loading arbitrary
# target chunks and must validate the destination *before* energy debit.
patch(portal,
"""        if(destination!=null){
            // Preserve original same-dimension route semantics.
            if(!(level.getBlockEntity(destination) instanceof EclipseKeystoneReceptacleBlockEntity other)""",
"""        if(destination!=null){
            // No forced chunk loading, self-link, broken frame, invalid
            // world height or out-of-border landing from stale matches.
            if(destination.equals(pos) ||
               !level.getChunkSource().hasChunk(destination.getX()>>4,destination.getZ()>>4) ||
               !validFrame(level,destination))return;
            BlockPos landing=destination.below(3);
            if(!level.isInWorldBounds(landing) || !level.isInWorldBounds(landing.above()) ||
               !level.getWorldBorder().isWithinBounds(landing) ||
               !level.getBlockState(landing).getCollisionShape(level,landing).isEmpty() ||
               !level.getBlockState(landing.above()).getCollisionShape(level,landing.above()).isEmpty())
                return;
            // Preserve original same-dimension route semantics.
            if(!(level.getBlockEntity(destination) instanceof EclipseKeystoneReceptacleBlockEntity other)""")

# The v1.44 removal hook only cleared the persisted index when the
# BlockEntity was present. A missing/corrupted BE must not leave stale gates.
patch(portal_block,
"""        if(!state.is(newState.getBlock()) && !level.isClientSide() &&
           level instanceof ServerLevel server &&
           level.getBlockEntity(pos) instanceof EclipseKeystoneReceptacleBlockEntity gate)
            gate.deactivate();
        super.onRemove(state,level,pos,newState,moving);""",
"""        if(!state.is(newState.getBlock()) && level instanceof ServerLevel server){
            EclipseKeystoneGatewayIndex.of(server.getServer()).remove(server,pos);
            if(server.getBlockEntity(pos) instanceof EclipseKeystoneReceptacleBlockEntity gate)
                gate.deactivate();
        }
        super.onRemove(state,level,pos,newState,moving);""")

props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.147")!=1:
    raise RuntimeError("CP7 v1.48 requires v1.47")
props.write_text(s.replace("mod_version=1.5.0-restored.147",
                           "mod_version=1.5.0-restored.148"),encoding="utf-8")
print("CP7 v1.48 SOURCE staged; Forge compile and 24+ GameTests NOT executed.")
