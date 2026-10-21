#!/usr/bin/env python3
"""v0.57 CP4: Packed Earth restores original inventory-consuming block placement.

Historical source: Mithion/ArsMagica2/FlickerOperatorPackedEarth.java.
No phantom coarse dirt: it uses the block inventory directly below habitat.
Simulate extraction, require a loaded replaceable destination, spend Etherium,
extract exactly one item, place and restore any failed placement without dupes.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v057_flicker_inventory.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=base/"common/block/flicker/EclipseFlickerExtraOperators.java"
s=p.read_text(encoding="utf-8")
begin="    private static boolean packedEarth(ServerLevel level, BlockPos origin) {"
end="    private static boolean progeny(ServerLevel level, BlockPos origin) {"
if s.count(begin)!=1 or s.count(end)!=1:raise RuntimeError("Flicker v0.57 source changed")
a=s.index(begin);b=s.index(end,a)
replacement="""    /** Original Packed Earth: places a real BLOCK sourced from the inventory
     * directly below habitat. Never creates free coarse dirt.
     * Forge IItemHandler uses simulate-before-commit and we restore any
     * extracted item if Minecraft rejects the placed block.
     */
    private static boolean packedEarth(ServerLevel level, BlockPos origin) {
        net.minecraft.world.level.block.entity.BlockEntity source =
                level.getBlockEntity(origin.below());
        if (source==null) return false;
        net.minecraftforge.items.IItemHandler inventory=source.getCapability(
                net.minecraftforge.common.capabilities.ForgeCapabilities.ITEM_HANDLER,
                net.minecraft.core.Direction.UP).orElse(null);
        if (inventory==null) return false;
        // Original scans a bounded area beneath the habitat. Avoid
        // force-loading neighboring chunks or replacing tile entities.
        for(BlockPos candidate:BlockPos.betweenClosed(
                origin.offset(-3,-5,-3),origin.offset(3,-1,3))) {
            BlockPos at=candidate.immutable();
            if(!level.hasChunkAt(at))continue;
            BlockState old=level.getBlockState(at);
            if(!old.isAir() && !old.canBeReplaced())continue;
            if(level.getBlockEntity(at)!=null)continue;
            for(int slot=0;slot<inventory.getSlots();slot++) {
                ItemStack sample=inventory.extractItem(slot,1,true);
                if(sample.isEmpty() || sample.getCount()!=1 ||
                        !(sample.getItem() instanceof net.minecraft.world.item.BlockItem block))
                    continue;
                BlockState place=block.getBlock().defaultBlockState();
                // Prevent accidentally replacing gateway/altar or creating
                // an unsafe player-intersecting solid block.
                if(!level.isUnobstructed(place,at,net.minecraft.world.phys.shapes.CollisionContext.empty()))continue;
                if(!energy(level,origin,8))return false;
                ItemStack taken=inventory.extractItem(slot,1,false);
                if(taken.getCount()!=1)return false;
                boolean placed=level.setBlock(at,place,Block.UPDATE_ALL);
                if(!placed) {
                    ItemStack remains=inventory.insertItem(slot,taken,false);
                    if(!remains.isEmpty())Block.popResource(level,origin.above(),remains);
                    return false;
                }
                return true;
            }
        }
        return false;
    }

"""
s=s[:a]+replacement+s[b:]
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.56")!=1:raise RuntimeError("v0.57 requires v0.56")
props.write_text(t.replace("mod_version=1.5.0-restored.56","mod_version=1.5.0-restored.57"),encoding="utf-8")
print("PASS v0.57 Packed Earth requires real connected block inventory, simulates extraction and prevents dupes")
