#!/usr/bin/env python3
"""Paket 3 CP12 v2.96: safe ten-slot Magic Broom NBT restoration.

Malformed saves could overwrite the SAME slot multiple times, silently
replacing a valid stored stack, and accepted oversized item counts.
Preserve legitimate saved slots, reject duplicate/malformed Slot tags
and impossible stack sizes. This is not a Minecraft/Forge test.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
 raise SystemExit("Usage: v296_cp12_broom_inventory_nbt_hardening.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity/EclipseMagicBroom.java"
s=p.read_text(encoding="utf-8")
old="""        items.clearContent();
        ListTag stored=tag.getList("cp12BroomInventory",Tag.TAG_COMPOUND);
        for(int i=0;i<stored.size();i++){
            CompoundTag item=stored.getCompound(i);
            int slot=item.getByte("Slot")&255;
            if(slot>=0&&slot<SLOT_COUNT)
                items.setItem(slot,ItemStack.of(item));
        }"""
new="""        items.clearContent();
        ListTag stored=tag.getList("cp12BroomInventory",Tag.TAG_COMPOUND);
        // Bad/duplicated legacy NBT must not overwrite an already
        // restored stack or inject oversized stacks into the container.
        // Correctly saved inventories are byte-for-byte equivalent.
        boolean[] restored=new boolean[SLOT_COUNT];
        for(int i=0;i<stored.size();i++){
            CompoundTag item=stored.getCompound(i);
            if(!item.contains("Slot",Tag.TAG_BYTE))continue;
            int slot=item.getByte("Slot")&255;
            if(slot>=SLOT_COUNT || restored[slot])continue;
            ItemStack decoded=ItemStack.of(item);
            if(decoded.isEmpty() || decoded.getCount()<=0
                ||decoded.getCount()>Math.min(decoded.getMaxStackSize(),
                                               items.getMaxStackSize()))continue;
            items.setItem(slot,decoded);
            restored[slot]=true;
        }"""
if s.count(old)!=1:raise RuntimeError("CP12 v2.96 Broom NBT anchor drift")
p.write_text(s.replace(old,new,1),encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.295")!=1:
 raise RuntimeError("CP12 v2.96 requires CP10 v2.95")
props.write_text(v.replace("mod_version=1.5.0-restored.295",
                            "mod_version=1.5.0-restored.296",1),encoding="utf-8")
print("CP12 v2.96 Broom NBT restore preserves first valid slot and rejects duplicated/impossible stacks; 0 Forge tests run")
