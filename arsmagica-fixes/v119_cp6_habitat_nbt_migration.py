#!/usr/bin/env python3
"""CP6 v1.19: safe upgrade of older worlds and hostile/malformed Habitat NBT.

The new slot must never be resized by external ItemStackHandler serialized
Size, especially when an existing pre-v1.13 world has no control tag.
Recover only one valid Focus/Jar Stack from Slot=0 and keep handler fixed 1.
Remove orphaned custom LIGHT blocks after slot removal/reload on server tick.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit(
    "Usage: v119_cp6_habitat_nbt_migration.py arsmagica-upstream")
root=Path(sys.argv[1])
f=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker/FlickerHabitatBlockEntity.java"
s=f.read_text(encoding="utf-8")
old='        control.deserializeNBT(tag.getCompound("eclipse_flicker_control"));'
new="""        // Do not deserialize a foreign NBT "Size" into the handler: this
        // block always has EXACTLY one slot. Legacy worlds have no key.
        ItemStack recovered=ItemStack.EMPTY;
        if(tag.contains("eclipse_flicker_control",net.minecraft.nbt.Tag.TAG_COMPOUND)){
            net.minecraft.nbt.CompoundTag serialized=tag.getCompound("eclipse_flicker_control");
            net.minecraft.nbt.ListTag items=serialized.getList(
                "Items",net.minecraft.nbt.Tag.TAG_COMPOUND);
            for(int i=0;i<Math.min(items.size(),16);i++){
                net.minecraft.nbt.CompoundTag entry=items.getCompound(i);
                if(entry.getInt("Slot")!=0)continue;
                ItemStack candidate=ItemStack.of(entry);
                if(!candidate.isEmpty() && control.isItemValid(0,candidate)){
                    recovered=candidate.copy();
                    recovered.setCount(1);
                    break;
                }
            }
        }
        control.setStackInSlot(0,recovered);"""
if s.count(old)!=1:raise RuntimeError("v1.19 Habitat deserialization anchor changed")
s=s.replace(old,new,1)
old='        if (level.isClientSide || !block.hasInstalledFocus()) return;'
new="""        if(level.isClientSide)return;
        if(!block.hasInstalledFocus()){
            // Restore lost/removed LIGHT blocks only in a live loaded server
            // level, never during NBT deserialization on a detached BE.
            if(block.operatorMode==1
                && block.operatorState.getBoolean("eclipse_flicker_has_light")){
                block.removeActiveLight();
                block.setChanged();
            }
            return;
        }"""
if s.count(old)!=1:raise RuntimeError("v1.19 slot-less tick anchor changed")
s=s.replace(old,new,1)
f.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.118")!=1:
    raise RuntimeError("v1.19 requires v1.18")
props.write_text(v.replace("mod_version=1.5.0-restored.118","mod_version=1.5.0-restored.119"),encoding="utf-8")
print("CP6 v1.19: malformed/missing NBT can no longer resize the 1-slot machine, orphan-light cleanup on server tick")
