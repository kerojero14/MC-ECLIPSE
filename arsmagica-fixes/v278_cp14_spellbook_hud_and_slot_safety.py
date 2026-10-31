#!/usr/bin/env python3
"""CP14 v2.78: SpellBook HUD scale/slot alignment and fail-safe
selected spell slot for server and client (Minecraft 1.20.1/Forge).

Original modern SpellBookHUD declares a draggable 148x22 pixel viewport,
but scales its contents to 75%, leaving the interaction/anchor box
larger than the visible panel and icons. Correct to 1:1 display.

SpellBookItem stores arbitrary "SelectedSlot" in stack NBT and on
normal right-click later calls getContainer(stack).setItem(rawSlot,...).
A malicious/migrated tag outside [0,8) could address a backup slot
or crash. Normalize the ACTIVE selection through Math.floorMod
before retrieval and writes, without modifying saved inventory slots.
Also repair off-by-one bounds of getSpell for 40 total slots.

ShapeGroupHUD uses physical window dimensions for configurable HUD
anchors; use GUI-scaled dimensions so HUD stays consistent when
GUI Scale > 1. No new network protocol, data migration, menus,
item/entity registration, recipes, or external asset dependencies.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v278_cp14_spellbook_hud_and_slot_safety.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace(relative, old, new):
 path=base/relative;s=path.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP14 v2.78 source anchor mismatch "+relative+" "+repr(old[:120]))
 path.write_text(s.replace(old,new,1),encoding="utf-8")
replace("common/item/spellbook/SpellBookItem.java",
 '''    public static int getSelectedSlot(ItemStack stack) {
        return stack.getOrCreateTag().getInt(SELECTED_SLOT_KEY);
    }''',
 '''    /** CP14: selected spell belongs only to eight HOTBAR slots.
     * Corrupt/old NBT must not point at backup inventory or beyond
     * bounds. floorMod is safe even for Integer.MIN_VALUE.
     */
    public static int cp14NormalizeActiveSlot(int slot) {
        return Math.floorMod(slot,ACTIVE_SPELL_SLOTS);
    }
    public static int getSelectedSlot(ItemStack stack) {
        return cp14NormalizeActiveSlot(
            stack.getOrCreateTag().getInt(SELECTED_SLOT_KEY));
    }''')
replace("common/item/spellbook/SpellBookItem.java",
 '''        stack.getOrCreateTag().putInt(SELECTED_SLOT_KEY, slot);''',
 '''        stack.getOrCreateTag().putInt(SELECTED_SLOT_KEY,
            cp14NormalizeActiveSlot(slot));''')
replace("common/item/spellbook/SpellBookItem.java",
 '''        if (slot > container.getContainerSize()) return ItemStack.EMPTY;''',
 '''        if (slot >= container.getContainerSize()) return ItemStack.EMPTY;''')
replace("client/hud/SpellBookHUD.java",
 '''            graphics.pose().scale(0.75f, 0.75f, 0.75f);''',
 '''            // The HUD's draggable viewport is 148x22. Scaling to 75%
            // misaligns visible icons, highlight and BetterHudLib bounds.
            // Render in GUI-scaled pixels, one sprite pixel per GUI pixel.''')
replace("client/hud/SpellBookHUD.java",
 '''        if (selected != -1) {''',
 '''        if (selected >= 0 && selected < SpellBookItem.ACTIVE_SPELL_SLOTS
            && selected < active.getContainerSize()) {''')
replace("client/hud/SpellBookHUD.java",
 '''            for (int i = 0; i < active.getContainerSize(); i++) {''',
 '''            for (int i = 0; i < Math.min(SpellBookItem.ACTIVE_SPELL_SLOTS,
                                             active.getContainerSize()); i++) {''')
replace("client/hud/ShapeGroupHUD.java",
 '''        int x = getX(window.getScreenWidth());
        int y = getY(window.getScreenHeight());''',
 '''        // BetterHudLib offsets are GUI-scaled coordinates.
        // Physical framebuffer pixels shift icons with GUI Scale > 1.
        int x = getX(window.getGuiScaledWidth());
        int y = getY(window.getGuiScaledHeight());''')
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.277")!=1:
 raise RuntimeError("CP14 v2.78 must follow v2.77")
props.write_text(s.replace("mod_version=1.5.0-restored.277",
                           "mod_version=1.5.0-restored.278"),encoding="utf-8")
print("CP14 v2.78 SpellBook HUD 148x22 correct scale, active slot NBT normalized, no backup writes, scaled ShapeGroup anchor; SOURCE ONLY")
