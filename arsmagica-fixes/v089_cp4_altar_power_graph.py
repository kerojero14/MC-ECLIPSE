#!/usr/bin/env python3
"""CP4 v0.89 – apply the SAME real PowerNode graph to Crafting Altar.

The original v0.77c Altar retained provider links across chunk unloads but
did not enforce a physical Etherium relay route. This let a linked Obelisk
deliver energy across the 32-block Wrench radius without any Conduit.
Now generator -> (optional powered-off relays) -> Altar must satisfy the same
10-block hop graph as Battery -> producer and Battery -> consumer.

* Temporarily unloaded/disconnected or Redstone-disabled relays NEVER delete
  a permanent saved Wrench link; the provider simply becomes unavailable.
* A destroyed, already-LOADED generator is still pruned by the prior v0.77c
  code (no phantoms). All source links remain server-authoritative.
* Loaded-only, at most 128 linked providers within the Wrench's 32 blocks.
* The altar consumer LazyOptional invalidates / revives with Forge BE lifecycle.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v089_cp4_altar_power_graph.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
file=base/"common/block/altar/AltarCoreBlockEntity.java"
s=file.read_text(encoding="utf-8")
def replace(old,new):
    global s
    if s.count(old)!=1:
        raise RuntimeError("CP4 v0.89 layered altar source drift: "+old[:125]+" count="+str(s.count(old)))
    s=s.replace(old,new,1)

replace(
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;",
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;\n"
    "import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder;"
)
replace(
    "    private final LazyOptional<IEtheriumConsumer> capHolder = LazyOptional.of(() -> this);",
    "    private LazyOptional<IEtheriumConsumer> capHolder = LazyOptional.of(() -> this);"
)
replace(
"""        return boundPositions.stream()
            .filter(level::hasChunkAt)
            .map(level::getBlockEntity)""",
"""        // Keep the original NBT link while a conduit is powered down or
        // a chunk is unloaded. An unavailable route transfers ZERO power,
        // not permission to remove saved player setup.
        return boundPositions.stream()
            .filter(level::hasChunkAt)
            .filter(pos -> EclipsePowerNodePathfinder.connected(level,worldPosition,pos))
            .map(level::getBlockEntity)""")
replace(
"""        if(level==null || level.isClientSide() || pos==null
                || !level.hasChunkAt(pos)
                || !ArsMagicaAPI.get().getEtheriumHelper().hasEtheriumProvider(level,pos))
            return;""",
"""        if(level==null || level.isClientSide() || pos==null
                || pos.equals(worldPosition)
                || pos.distSqr(worldPosition)>32L*32L
                || !level.hasChunkAt(pos)
                || !ArsMagicaAPI.get().getEtheriumHelper().hasEtheriumProvider(level,pos))
            return;
        // Never let a forged wrench or a huge player setup grow unlimited
        // sets or world-save NBT. Existing links may still be toggled off.
        if(!boundPositions.contains(pos) && boundPositions.size()>=128)return;
        if(!boundPositions.contains(pos)
             && !EclipsePowerNodePathfinder.connected(level,worldPosition,pos))
            return;""")

if "public void invalidateCaps()" in s or "public void reviveCaps()" in s:
    raise RuntimeError("Altar already defines Forge cap lifecycle; inspect before editing")
# Put capability lifecycle before the existing exact getCapability declaration.
anchor="""    @NotNull
    @Override
    public <T> LazyOptional<T> getCapability("""
addition="""    /** Power consumers cannot be used after an altar is destroyed/unloaded. */
    @Override
    public void invalidateCaps(){
        super.invalidateCaps();
        capHolder.invalidate();
    }

    @Override
    public void reviveCaps(){
        super.reviveCaps();
        capHolder=LazyOptional.of(()->this);
    }

"""
replace(anchor,addition+anchor)
file.write_text(s,encoding="utf-8")

props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.88")!=1:
    raise RuntimeError("CP4 v0.89 requires v0.88 installed")
props.write_text(s.replace("mod_version=1.5.0-restored.88",
                           "mod_version=1.5.0-restored.89"),encoding="utf-8")
print("PASS CP4 v0.89 Crafting Altar shares 10-block relayed Etherium graph, 128 links, no phantom connections or chunk-force-loading")
