#!/usr/bin/env python3
"""CP6 v1.24: prevent hostile/legacy Habitat ItemHandler NBT resizing and
remove ghost-light after Focus extraction, including automation/UI changes.

CP6 v1.13 implemented ItemStackHandler(1), but deserializeNBT trusts the
serialized Size field. A malicious/malformed save can turn a historical one
slot into zero or many slots. Rebuild ONLY allowed Slot=0 items manually.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v124_cp6_habitat_nbt_and_light_safety.py arsmagica-upstream")
root=Path(sys.argv[1])
be=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker/FlickerHabitatBlockEntity.java"
s=be.read_text(encoding="utf-8")
old="""        originalOperatorSlot.setStackInSlot(0, ItemStack.EMPTY);
        if (tag.contains("eclipse_flicker_single_slot", Tag.TAG_COMPOUND)) {
            originalOperatorSlot.deserializeNBT(tag.getCompound("eclipse_flicker_single_slot"));
            ItemStack restored=originalOperatorSlot.getStackInSlot(0);
            if (!originalOperatorSlot.isItemValid(0, restored) || restored.getCount()>1)
                originalOperatorSlot.setStackInSlot(0, ItemStack.EMPTY);
        }"""
new="""        // Never trust serialized ItemStackHandler.Size. The historical
        // Habitat must have exactly one operator slot after ANY load.
        originalOperatorSlot.setStackInSlot(0, ItemStack.EMPTY);
        if (tag.contains("eclipse_flicker_single_slot", Tag.TAG_COMPOUND)) {
            net.minecraft.nbt.CompoundTag record=
                tag.getCompound("eclipse_flicker_single_slot");
            net.minecraft.nbt.ListTag entries=record.getList("Items",Tag.TAG_COMPOUND);
            for(int n=0;n<Math.min(entries.size(),16);n++){
                CompoundTag stackTag=entries.getCompound(n);
                if(stackTag.getByte("Slot")!=0)continue;
                ItemStack candidate=ItemStack.of(stackTag);
                if(candidate.isEmpty() || candidate.getCount()!=1 ||
                    !originalOperatorSlot.isItemValid(0,candidate))continue;
                originalOperatorSlot.setStackInSlot(0,candidate);
                break;
            }
        }"""
if s.count(old)!=1:raise RuntimeError("CP6 v1.24 expected legacy source NBT block")
s=s.replace(old,new,1)
old="""        if (installed.isEmpty() || !(installed.getItem() instanceof FlickerFocusItem))
            return;"""
new="""        if (installed.isEmpty() || !(installed.getItem() instanceof FlickerFocusItem)) {
            // GUI, hopper and other ItemHandlers can remove a Focus
            // without going through the block's sneak-click handler.
            // Clean up only the Light block owned by this Habitat.
            if(block.operatorMode==1
                && block.operatorState.getBoolean("eclipse_flicker_has_light"))
                block.removeActiveLight();
            return;
        }"""
if s.count(old)!=1:raise RuntimeError("CP6 v1.24 expected Focus tick guard")
s=s.replace(old,new,1)
be.write_text(s,encoding="utf-8")
p=root/"gradle.properties";v=p.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.123")!=1:raise RuntimeError("CP6 v1.24 requires v1.23")
p.write_text(v.replace("mod_version=1.5.0-restored.123",
    "mod_version=1.5.0-restored.124"),encoding="utf-8")
print("PASS CP6 v1.24: fixed 1-slot load against corrupt Size/Slot, source-only light cleanup after any Focus removal")
