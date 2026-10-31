#!/usr/bin/env python3
"""CP14 v2.79: 1.20.1 SpellBook/ShapeGroup HUD correctness and
the actual off-by-one/corrupt-slot SpellBook usage crash.

- SpellBookHUD renders its genuine 148x22 background at 148x22
  displayed pixels. Prior hardcoded 0.75 scale made 8 magic icons
  smaller than their configured draggable HUD.
- Never paint a selection marker outside the 8 active spell slots;
  handle corrupt NBT without index crash.
- ShapeGroupHUD uses Minecraft GUI-scaled, NOT physical pixel width,
  and draws only its actual 5-slot allotted area.
- SpellBookItem.getSpell() previously tested slot>40, not >=40:
  getItem(40) throws in the underlying 8+32 Container. Fix it.
- A corrupted SelectedSlot is not allowed to setItem(-1) or backup
  slots via the cast item.Use() path. Stay server authoritative and
  do not invent a new UI packet or change normal spell selection.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v279_cp14_spellbook_and_shape_hud_corrections.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(path,a,b):
 p=base/path;s=p.read_text(encoding="utf-8")
 if s.count(a)!=1:raise RuntimeError("CP14 v279 patch source drift: "+path+" anchor "+repr(a[:90]))
 p.write_text(s.replace(a,b,1),encoding="utf-8")
patch("client/hud/SpellBookHUD.java",
 '''        if (selected != -1) {
            graphics.pose().pushPose();
            graphics.pose().scale(0.75f, 0.75f, 0.75f);''',
 '''        // Our 148x22 BetterHudLib draggable bounds MUST match the
        // displayed texture. Former 0.75 scaling reduced visual width
        // to 111px while leaving a 148px interactive anchor.
        if (selected >= 0 &&
            selected < Math.min(SpellBookItem.ACTIVE_SPELL_SLOTS,
                                active.getContainerSize())) {
            graphics.pose().pushPose();''')
patch("client/hud/SpellBookHUD.java",
 '''            for (int i = 0; i < active.getContainerSize(); i++) {''',
 '''            for (int i = 0; i < Math.min(
                     SpellBookItem.ACTIVE_SPELL_SLOTS,active.getContainerSize()); i++) {''')
patch("client/hud/ShapeGroupHUD.java",
 '''        int x = getX(window.getScreenWidth());
        int y = getY(window.getScreenHeight());
        for (int i = 0; i < shapeGroups.size(); i++) {''',
 '''        // HUD anchors are in SCALED GUI pixels; the monitor's
        // raw resolution can be 2x/3x larger with GUI-scale > 1.
        int x = getX(window.getGuiScaledWidth());
        int y = getY(window.getGuiScaledHeight());
        // This HUDElement is registered as exactly FIVE cells wide.
        for (int i = 0; i < Math.min(5,shapeGroups.size()); i++) {''')
patch("common/item/spellbook/SpellBookItem.java",
 '''        InteractionResultHolder<ItemStack> use = getSelectedSpell(itemInHand).use(level, player, usedHand);''',
 '''        // Malformed or stale SelectedSlot NBT must not make the
        // spellbook cast a BACKUP spell or setItem at negative index.
        int cp14Selected=getSelectedSlot(itemInHand);
        if(cp14Selected<0||cp14Selected>=ACTIVE_SPELL_SLOTS)
            return InteractionResultHolder.pass(itemInHand);
        InteractionResultHolder<ItemStack> use = getSelectedSpell(itemInHand).use(level, player, usedHand);''')
patch("common/item/spellbook/SpellBookItem.java",
 '''        return selectedSpell.getItem().useOn(context);''',
 '''        int cp14Selected=getSelectedSlot(itemInHand);
        if(cp14Selected<0||cp14Selected>=ACTIVE_SPELL_SLOTS)
            return InteractionResult.PASS;
        return selectedSpell.getItem().useOn(context);''')
patch("common/item/spellbook/SpellBookItem.java",
 '''        if (slot > container.getContainerSize()) return ItemStack.EMPTY;''',
 '''        if (slot >= container.getContainerSize()) return ItemStack.EMPTY;''')
patch("common/item/spellbook/SpellBookItem.java",
 '''    public static ItemStack getSelectedSpell(ItemStack stack) {
        return getSpell(stack, getSelectedSlot(stack));
    }''',
 '''    public static ItemStack getSelectedSpell(ItemStack stack) {
        int selected=getSelectedSlot(stack);
        // The first 8 spell slots are castable. The other 32 are
        // BACKUP STORAGE, never a valid selected cast slot.
        if(selected<0||selected>=ACTIVE_SPELL_SLOTS)return ItemStack.EMPTY;
        return getSpell(stack,selected);
    }''')
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.278")!=1:
 raise RuntimeError("CP14 v2.79 must follow v2.78")
props.write_text(s.replace("mod_version=1.5.0-restored.278",
                           "mod_version=1.5.0-restored.279"),encoding="utf-8")
print("CP14 v2.79: native 148x22 SpellBook HUD, 5-cell GUI-scaled ShapeGroup HUD and safe active-book spell selection; source only")
