#!/usr/bin/env python3
"""CP6 v1.14 – actually operable single Focus slot in the habitat block.

Right-click with Focus deposits one real item into the historical slot;
sneak + empty hand removes it. Dropping the actual slot stack on break
prevents silent loss. The operator is active only while Focus is installed.
A real Flicker Jar has not been ported yet, so we do not fake one.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v114_cp6_focus_slot_interaction.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker"
block=base/"FlickerBlock.java";hab=base/"FlickerHabitatBlockEntity.java"
s=block.read_text(encoding="utf-8")
a="""        if (!(player.getItemInHand(hand).getItem() instanceof FlickerFocusItem)) {
            if (player.getItemInHand(hand).isEmpty()) {
                if (!level.isClientSide()) player.displayClientMessage(
                    Component.translatable("message.arsmagicalegacy.flicker_current", FlickerFocusItem.operatorName(habitat.getOperatorMode())), true);
                return InteractionResult.sidedSuccess(level.isClientSide());
            }
            return InteractionResult.PASS;
        }
        if (!level.isClientSide()) {
            int mode = FlickerFocusItem.getMode(player.getItemInHand(hand));
            habitat.setOperatorMode(mode);
            player.displayClientMessage(Component.translatable("message.arsmagicalegacy.flicker_configured", FlickerFocusItem.operatorName(mode)), true);
        }
        return InteractionResult.sidedSuccess(level.isClientSide());"""
b="""        var slot=habitat.getOriginalOperatorSlot();
        var held=player.getItemInHand(hand);
        // Empty-hand + sneak removes the EXACT stored Focus; only the server
        // mutates items and world state. Inventory overflow remains droppable.
        if (player.isShiftKeyDown() && held.isEmpty()) {
            if (slot.getStackInSlot(0).isEmpty()) return InteractionResult.PASS;
            if (!level.isClientSide()) {
                habitat.removeActiveLight();
                var removed=slot.extractItem(0,1,false);
                if (!removed.isEmpty()) player.getInventory().placeItemBackInInventory(removed);
            }
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        if (held.getItem() instanceof FlickerFocusItem) {
            if (!slot.getStackInSlot(0).isEmpty())
                return InteractionResult.PASS; // no overwriting or free Focus
            if (!level.isClientSide()) {
                int mode=FlickerFocusItem.getMode(held);
                var one=held.copy();
                one.setCount(1);
                if (slot.insertItem(0,one,true).isEmpty()) {
                    var leftover=slot.insertItem(0,one,false);
                    if (leftover.isEmpty()) {
                        if (!player.getAbilities().instabuild) held.shrink(1);
                        habitat.setOperatorMode(mode);
                        player.displayClientMessage(Component.translatable(
                            "message.arsmagicalegacy.flicker_configured",
                            FlickerFocusItem.operatorName(mode)),true);
                    }
                }
            }
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        if (held.isEmpty()) {
            if (!level.isClientSide()) player.displayClientMessage(
                Component.translatable("message.arsmagicalegacy.flicker_current",
                    FlickerFocusItem.operatorName(habitat.getOperatorMode())),true);
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        return InteractionResult.PASS;"""
if s.count(a)!=1:raise RuntimeError("v114 block right-click source drift")
s=s.replace(a,b,1)
a="""            habitat.removeActiveLight();
        }
        super.onRemove(oldState,level,pos,newState,moving);"""
b="""            habitat.removeActiveLight();
            if (!level.isClientSide()) {
                var slot=habitat.getOriginalOperatorSlot();
                var stored=slot.extractItem(0,1,false);
                if (!stored.isEmpty()) popResource(level,pos,stored);
            }
        }
        super.onRemove(oldState,level,pos,newState,moving);"""
if s.count(a)!=1:raise RuntimeError("v114 block destruction source drift")
s=s.replace(a,b,1)
block.write_text(s,encoding="utf-8")
s=hab.read_text(encoding="utf-8")
a="""        if (level.isClientSide || level.getGameTime() % 40 != 0) return;
        if (block.operatorMode == 1) {"""
b="""        if (level.isClientSide || level.getGameTime() % 40 != 0) return;
        // A bare Habitat may not operate a remembered mode for free.
        // Mode is derived from the real server inventory, not client NBT.
        ItemStack installed=block.originalOperatorSlot.getStackInSlot(0);
        if (installed.isEmpty() || !(installed.getItem() instanceof FlickerFocusItem))
            return;
        int active=FlickerFocusItem.getMode(installed);
        if (active!=block.operatorMode) block.setOperatorMode(active);
        if (block.operatorMode == 1) {"""
if s.count(a)!=1:raise RuntimeError("v114 habitat server tick source drift")
s=s.replace(a,b,1);hab.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.113")!=1:raise RuntimeError("v114 requires v113")
props.write_text(v.replace("mod_version=1.5.0-restored.113","mod_version=1.5.0-restored.114"),encoding="utf-8")
print("CP6 v1.14: actual right-click Focus insertion, sneak recovery, drop on break, server-only active slot binding")
