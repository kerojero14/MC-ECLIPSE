#!/usr/bin/env python3
"""CP6 v1.12: original Etherium prices for habitat modes 0..2.

Reference: original 1.10.2 FlickerOperatorItemTransport/Light/Interdiction
PowerPerOperation() examined with javap. Light is free; Interdiction inherits
Containment's 5; ItemTransport consumes 10 only after real extraction.
This remains a partial port: historical one-slot jar/focus inventory and
upgrade affinities are tracked separately, not misrepresented as completed.
"""
from pathlib import Path
import sys

if len(sys.argv)!=2:
    raise SystemExit("Usage: v112_cp6_habitat_base_cost_integrity.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker"
habitat=src/"FlickerHabitatBlockEntity.java"
operators=src/"EclipseFlickerOperators.java"

def patch(path, before, after):
    text=path.read_text(encoding="utf-8")
    count=text.count(before)
    if count!=1:
        raise RuntimeError(f"CP6 v1.12 drift in {path.name}: expected one source anchor; got {count}")
    path.write_text(text.replace(before,after,1),encoding="utf-8")

# In AM2 this operator does not consume Etherium. Keep the actual light
# state placement and persisted BlockPos from the existing implementation.
patch(operators,
    "        if (EtheriumNetwork.take(level, habitat, 4) != 4) return false;\n"
    "        if (level.setBlock(at, Blocks.LIGHT.defaultBlockState().setValue(BlockStateProperties.LEVEL, 13), Block.UPDATE_ALL)) {",
    "        // AM2 FlickerOperatorLight.PowerPerOperation() == 0.\n"
    "        // Only place in already loaded air; do not invent an energy fee.\n"
    "        if (level.setBlock(at, Blocks.LIGHT.defaultBlockState().setValue(BlockStateProperties.LEVEL, 13), Block.UPDATE_ALL)) {")
patch(operators,
    "if (targets.isEmpty() || EtheriumNetwork.take(level,habitat,6) != 6) return false;",
    "if (targets.isEmpty() || EtheriumNetwork.take(level,habitat,\n"
    "                EclipseFlickerExtraOperators.originalOperationCost(2))\n"
    "                != EclipseFlickerExtraOperators.originalOperationCost(2)) return false;")

before="""        for (int i=0; i<source.inventory().getSlots(); ++i) {
            ItemStack preview = source.inventory().extractItem(i,1,true);
            if (preview.isEmpty()) continue;
            for (int j=0; j<target.inventory().getSlots(); ++j) {
                ItemStack rejected = target.inventory().insertItem(j,preview,true);
                if (!rejected.isEmpty()) continue;
                // Do not extract the item when no energy can pay the full cost.
                if (EtheriumNetwork.take(level,pos,5) != 5) return;
                ItemStack moved = source.inventory().extractItem(i,1,false);
                if (moved.isEmpty()) return;
                ItemStack leftover = target.inventory().insertItem(j,moved,false);
                if (!leftover.isEmpty()) {
                    ItemStack back = source.inventory().insertItem(i,leftover,false);
                    if (!back.isEmpty()) Block.popResource(level,pos,back);
                }
                block.setChanged();
                return; // one stack item per 40 ticks per habitat
            }
        }"""
after="""        // One real item per operation, using original 10 Etherium.
        // Never charge just because a simulated source extraction succeeds.
        // Forge handlers may disagree with their simulation: do not allow
        // a different actual stack into an already-previewed destination.
        for (int i=0; i<Math.min(source.inventory().getSlots(),54); ++i) {
            ItemStack preview = source.inventory().extractItem(i,1,true);
            if (preview.isEmpty() || preview.getCount()!=1) continue;
            for (int j=0; j<Math.min(target.inventory().getSlots(),54); ++j) {
                if (!target.inventory().insertItem(j,preview,true).isEmpty()) continue;
                ItemStack moved = source.inventory().extractItem(i,1,false);
                if (moved.isEmpty()) continue;
                if (moved.getCount()!=1 || !ItemStack.isSameItemSameTags(preview,moved)
                        || !target.inventory().insertItem(j,moved,true).isEmpty()) {
                    restoreTransport(source.inventory(),i,moved,level,pos);
                    continue;
                }
                int cost=EclipseFlickerExtraOperators.originalOperationCost(0);
                if (EtheriumNetwork.take(level,pos,cost)!=cost) {
                    restoreTransport(source.inventory(),i,moved,level,pos);
                    return;
                }
                ItemStack leftover=target.inventory().insertItem(j,moved,false);
                if (!leftover.isEmpty()) restoreTransport(source.inventory(),i,leftover,level,pos);
                block.setChanged();
                return; // original one-item operation, once per scheduled tick
            }
        }"""
# Insert a shared rollback helper before the tick method, without introducing
# any additional inventory slots or trusting a client-supplied action.
s=habitat.read_text(encoding="utf-8")
if s.count(before)!=1 or s.count("    public static void tick(Level level, BlockPos pos, FlickerHabitatBlockEntity block) {")!=1:
    raise RuntimeError("CP6 v1.12 unexpected habitat tick or item transport source")
s=s.replace(before,after,1)
anchor="    public static void tick(Level level, BlockPos pos, FlickerHabitatBlockEntity block) {"
helper="""    private static void restoreTransport(IItemHandler inventory, int slot,
                                         ItemStack withdrawn, Level level, BlockPos pos) {
        if (withdrawn.isEmpty()) return;
        ItemStack remainder=inventory.insertItem(slot,withdrawn,false);
        if (!remainder.isEmpty()) Block.popResource(level,pos,remainder);
    }

"""
s=s.replace(anchor,helper+anchor,1)
habitat.write_text(s,encoding="utf-8")

props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.111")!=1:
    raise RuntimeError("CP6 v1.12 must follow v1.11")
props.write_text(v.replace("mod_version=1.5.0-restored.111",
                            "mod_version=1.5.0-restored.112"),encoding="utf-8")
print("PASS CP6 v1.12: original 0/5/10 base-mode energy; server transport validates actual 1-item withdrawal and restores failures")
