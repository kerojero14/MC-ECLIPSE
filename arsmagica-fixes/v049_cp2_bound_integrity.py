#!/usr/bin/env python3
"""CP2 final hardening: reject forged/mismatched bound equipment snapshots."""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v049_cp2_bound_integrity.py arsmagica-upstream")
root=Path(sys.argv[1]); base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=base/"common/handler/BoundToolHandler.java"
s=p.read_text(encoding="utf-8")
anchor="        if (restored.getCount() != 1 || restored.getItem() != AMItems.SPELL.get()) return ItemStack.EMPTY;\n        return restored;"
if s.count(anchor)!=1: raise RuntimeError("Bound equipment snapshot validator changed")
replacement="""        if (restored.getCount() != 1 || restored.getItem() != AMItems.SPELL.get()) return ItemStack.EMPTY;
        // Every bound tool must carry the exact catalyst that created it.
        // Reject creative/command-injected NBT pointing to another tool type:
        // such stacks must never be used to cast arbitrary stored spells.
        if (!restored.hasTag() || !restored.getTag().contains(
                com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.EclipseAltarConsumables.BINDING_TYPE_KEY, 3))
            return ItemStack.EMPTY;
        int type = restored.getTag().getInt(
                com.github.minecraftschurlimods.arsmagicalegacy.common.block.altar.EclipseAltarConsumables.BINDING_TYPE_KEY);
        boolean matching = switch (type) {
            case 0 -> bound.is(AMItems.BOUND_SWORD.get());
            case 1 -> bound.is(AMItems.BOUND_PICKAXE.get());
            case 2 -> bound.is(AMItems.BOUND_AXE.get());
            case 3 -> bound.is(AMItems.BOUND_SHOVEL.get());
            case 4 -> bound.is(AMItems.BOUND_HOE.get());
            case 5 -> bound.is(AMItems.BOUND_BOW.get());
            case 6 -> bound.is(AMItems.BOUND_SHIELD.get());
            default -> false;
        };
        if (!matching) return ItemStack.EMPTY;
        return restored;"""
s=s.replace(anchor,replacement)
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.48")!=1: raise RuntimeError("Requires v0.48")
props.write_text(t.replace("mod_version=1.5.0-restored.48","mod_version=1.5.0-restored.49"),encoding="utf-8")
print("PASS CP2: bound item and original crafted catalyst must match exactly")
