#!/usr/bin/env python3
"""Merged Forge source regression tests for six original Binding catalysts,
tool-type selection, upkeep, no dupes, Bound Hoe and Bound Bow ammunition.
"""
from pathlib import Path
import sys,re
if len(sys.argv)!=2: raise SystemExit("Usage: test_v048_cp2_binding_fidelity.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
b=(base/"common/spell/shape/Binding.java").read_text(encoding="utf-8")
tools=(base/"common/item/BoundTools.java").read_text(encoding="utf-8")
handler=(base/"common/handler/BoundToolHandler.java").read_text(encoding="utf-8")
altar=(base/"common/block/altar/AltarCoreBlockEntity.java").read_text(encoding="utf-8")
items=(base/"common/init/AMItems.java").read_text(encoding="utf-8")
cons=(base/"common/block/altar/EclipseAltarConsumables.java").read_text(encoding="utf-8")
for n,target in enumerate(["SWORD","PICKAXE","AXE","SHOVEL","HOE","BOW","SHIELD"]):
    assert f"case {n} -> AMItems.BOUND_{target}.get();" in b,(n,target)
    assert f"AMItems.BINDING_CATALYST_{target}.get()" in cons,target
    assert f"BOUND_{target} =" in items,target
assert "player.getOffhandItem()" not in b, "Binding must be chosen only at altar"
assert "if (chosen == null) return SpellCastResult.EFFECT_FAILED;" in b
assert "original.getTag().contains(" in b and "EclipseAltarConsumables.BINDING_TYPE_KEY" in b
assert "tag.put(ORIGINAL_KEY, original.save(new CompoundTag()))" in b
assert "player.setItemInHand(InteractionHand.MAIN_HAND, bound);" in b
assert "level.isClientSide || !(caster instanceof Player player)" in b
assert "onBoundHoeTilled(context.getItemInHand(), context, player)" in tools
assert "result.consumesAction()" in tools
assert "context.getLevel().isClientSide()" in tools
assert "player != null && !player.isShiftKeyDown()" in tools
assert "context.getClickLocation(), context.getClickedFace()" in handler
assert "player.getProjectile(stack)" in tools
assert "ammo.isEmpty() && !creative" in tools
assert "hasInfinity && ammo.is(Items.ARROW)" in tools
assert "ammo.shrink(1)" in tools
assert "arrowItem.createArrow(level, ammo, player)" in tools
assert "attachSpellToArrow(stack, arrow)" in tools
assert "Arrow arrow = new Arrow(level, player)" not in tools
for n in ("Enchantments.INFINITY_ARROWS", "Enchantments.POWER_ARROWS",
          "Enchantments.PUNCH_ARROWS","Enchantments.FLAMING_ARROWS"):
    assert n in tools,n
assert 'public static final float UPKEEP_PER_TICK = 0.4f' in handler
assert "player.getInventory().setItem(slot, original);" in handler
assert "onBoundToss(ItemTossEvent event)" in handler
assert "onBoundDeath(LivingDropsEvent event)" in handler
assert "restoreStack(player.getItemInHand(hand))" in handler
assert "if (restored.getCount() != 1 || restored.getItem() != AMItems.SPELL.get())" in handler
assert "eclipseBindingType < 0" in altar
assert "stack.getOrCreateTag().putInt(EclipseAltarConsumables.BINDING_TYPE_KEY, eclipseBindingType)" in altar
assert "mod_version=1.5.0-restored.48" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS CP2: strict catalyst mapping 6+1, 0.4 mana/tick, no duplication, hoe, arrows, drop/death/rebind")
