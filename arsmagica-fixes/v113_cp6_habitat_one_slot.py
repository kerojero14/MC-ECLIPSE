#!/usr/bin/env python3
"""CP6 v1.13: Forge-backed, persisted single habitat Focus/Jar slot.
The authentic 1.10.2 ContainerFlickerHabitat has exactly ONE slot at (79,47);
normal habitat: jar or focus, upgrade habitat: jar only. This patch restores
a real server-side slot and safe capability lifecycle, without inventing a
second filter slot or claiming the missing Jar entity is registered.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v113_cp6_habitat_one_slot.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker/FlickerHabitatBlockEntity.java"
s=p.read_text(encoding="utf-8")
def patch(old,new):
    global s
    if s.count(old)!=1:raise RuntimeError("v1.13 habitat source drift: "+old[:90]+" count="+str(s.count(old)))
    s=s.replace(old,new,1)
patch("import net.minecraft.world.item.ItemStack;","""import net.minecraft.world.item.ItemStack;
import net.minecraft.nbt.Tag;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.util.LazyOptional;
import net.minecraftforge.items.ItemStackHandler;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem;""")
patch("    private int operatorMode = 0;","""    private int operatorMode = 0;

    // 1.10.2 ContainerFlickerHabitat: ONE slot, stack limit 1.
    // Jar support is intentionally gated on the actual Item registration,
    // rather than accepting any arbitrary object as a fake captured Flicker.
    private final ItemStackHandler originalOperatorSlot = new ItemStackHandler(1) {
        @Override public int getSlotLimit(int slot) { return 1; }
        @Override public boolean isItemValid(int slot, @NotNull ItemStack stack) {
            return slot == 0 && stack.getItem() instanceof FlickerFocusItem;
        }
        @Override protected void onContentsChanged(int slot) {
            FlickerHabitatBlockEntity.this.setChanged();
        }
    };
    private LazyOptional<net.minecraftforge.items.IItemHandler> operatorCapability =
        LazyOptional.of(() -> originalOperatorSlot);

    /** Historical slot 0; mutation must remain on the logical server. */
    public ItemStackHandler getOriginalOperatorSlot() { return originalOperatorSlot; }
""")
patch("        tag.putInt(\"eclipse_flicker_mode\", operatorMode);","""        tag.putInt("eclipse_flicker_mode", operatorMode);
        tag.put("eclipse_flicker_single_slot", originalOperatorSlot.serializeNBT());""")
patch("        operatorMode = Math.max(0, Math.min(com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem.NAMES.length - 1, tag.getInt(\"eclipse_flicker_mode\")));",
"""        operatorMode = Math.max(0, Math.min(com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem.NAMES.length - 1, tag.getInt("eclipse_flicker_mode")));
        originalOperatorSlot.setStackInSlot(0, ItemStack.EMPTY);
        if (tag.contains("eclipse_flicker_single_slot", Tag.TAG_COMPOUND)) {
            originalOperatorSlot.deserializeNBT(tag.getCompound("eclipse_flicker_single_slot"));
            ItemStack restored=originalOperatorSlot.getStackInSlot(0);
            if (!originalOperatorSlot.isItemValid(0, restored) || restored.getCount()>1)
                originalOperatorSlot.setStackInSlot(0, ItemStack.EMPTY);
        }""")
patch("    private record Endpoint(BlockPos position, IItemHandler inventory) {}",
"""    @Override
    public <T> LazyOptional<T> getCapability(@NotNull Capability<T> cap,
                                              @Nullable Direction side) {
        if (cap == ForgeCapabilities.ITEM_HANDLER)
            return operatorCapability.cast();
        return super.getCapability(cap,side);
    }

    @Override public void invalidateCaps() {
        super.invalidateCaps();
        operatorCapability.invalidate();
    }
    @Override public void reviveCaps() {
        super.reviveCaps();
        operatorCapability=LazyOptional.of(() -> originalOperatorSlot);
    }

    private record Endpoint(BlockPos position, IItemHandler inventory) {}""")
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.112")!=1:raise RuntimeError("v1.13 requires v1.12")
props.write_text(v.replace("mod_version=1.5.0-restored.112","mod_version=1.5.0-restored.113"),encoding="utf-8")
print("CP6 v1.13: one persisted Forge habitat operator slot (Focus only until real Jar registered); no additional fake filter slots")
