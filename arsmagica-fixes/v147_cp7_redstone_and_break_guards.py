#!/usr/bin/env python3
"""CP7 v1.47: prevent redstone-open placement/bypass of Keystone security blocks.

Original 1.10.2 locking semantics: only an authorized key may manually
toggle a Keystone Door/Trapdoor, and only a spell sequence may open the
Spell-Sealed Door. Vanilla placement reads neighbor power BEFORE neighborChanged.
This patch handles both placement and subsequent redstone updates.
Also fails closed when a protected block is missing its BlockEntity.

Source implementation ONLY. No Forge build, runtime or game tests claimed.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: v147_cp7_redstone_and_break_guards.py arsmagica-upstream")

root = Path(sys.argv[1])
src = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def patch(rel, old, new):
    path = src / rel
    data = path.read_text(encoding="utf-8")
    if data.count(old) != 1:
        raise RuntimeError("CP7 v1.47 source drift: " + rel + " / " + repr(old[:110]))
    path.write_text(data.replace(old, new, 1), encoding="utf-8")

# Vanilla DoorBlock.getStateForPlacement() initializes OPEN/POWERED from
# neighbor redstone even when neighborChanged() is overridden.
# Override both entry points. Preserve legitimate hand/key toggling via use().
door = "common/block/keystone/EclipseKeystoneDoorBlock.java"
trap = "common/block/keystone/EclipseKeystoneTrapdoorBlock.java"
spell = "common/block/keystone/EclipseSpellSealedDoorBlock.java"
anchor = "    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){"
placement = """    /** Initial redstone may NEVER unlock a Keystone protected block. */
    @Override public BlockState getStateForPlacement(
            net.minecraft.world.item.context.BlockPlaceContext context){
        BlockState state=super.getStateForPlacement(context);
        return state==null?null:state.setValue(POWERED,false).setValue(OPEN,false);
    }
"""
redstone = """    /** Vanilla powered-state updates would bypass the inventory key check. */
    @Override public void neighborChanged(BlockState state,Level level,BlockPos pos,
            net.minecraft.world.level.block.Block neighbor,BlockPos from,
            boolean moving){
        // Intentionally ignore redstone, but keep DoorBlock/TrapDoorBlock
        // updateShape logic for normal double-height/support behavior.
    }
"""
patch(door,anchor,placement+redstone+anchor)
patch(trap,anchor,placement+redstone+anchor)
# v1.39 already overrides neighborChanged() for the spell-sealed door.
# Only add the missing placement protection.
patch(spell,anchor,placement+anchor)

# Existing break listeners reject an unauthorized player only when the
# expected BlockEntity exists. Corrupted/missing BEs must not allow a
# protected locked block to be destroyed without any authorization.
b = "common/block/keystone/EclipseKeystoneBreakProtection.java"
patch(b,
"""            if(player!=null && !player.level().isClientSide()
                && player.level().getBlockEntity(event.getPos())
                    instanceof EclipseKeystoneChestBlockEntity chest
                && !chest.canAccess(player)) {""",
"""            if(player!=null && !player.level().isClientSide()
                && !(player.level().hasChunkAt(event.getPos())
                    && player.level().getBlockEntity(event.getPos())
                        instanceof EclipseKeystoneChestBlockEntity chest
                    && chest.canAccess(player))) {""")
patch(b,
"""            if(player.level().hasChunkAt(keyPos)
                 && player.level().getBlockEntity(keyPos)
                       instanceof EclipseKeystoneLockBlockEntity be
                 && !be.canAccess(player)){""",
"""            if(!(player.level().hasChunkAt(keyPos)
                 && player.level().getBlockEntity(keyPos)
                       instanceof EclipseKeystoneLockBlockEntity be
                 && be.canAccess(player))){""")
patch(b,
"""            if(player.level().hasChunkAt(actual)
              && player.level().getBlockEntity(actual) instanceof
                    EclipseSpellSealedDoorBlockEntity sealed
              && !sealed.canAccess(player)){""",
"""            if(!(player.level().hasChunkAt(actual)
              && player.level().getBlockEntity(actual) instanceof
                    EclipseSpellSealedDoorBlockEntity sealed
              && sealed.canAccess(player))){""")

props = root / "gradle.properties"
text = props.read_text(encoding="utf-8")
if text.count("mod_version=1.5.0-restored.146") != 1:
    raise RuntimeError("CP7 v1.47 requires v1.46")
props.write_text(text.replace("mod_version=1.5.0-restored.146",
                              "mod_version=1.5.0-restored.147"), encoding="utf-8")
print("CP7 v1.47 source staged: redstone placement+updates guarded, missing-BE break fails closed. NO tests run.")
