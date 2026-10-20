#!/usr/bin/env python3
"""CP2 Binding equipment parity fixes, applied after v0.47.

Original reference: Mithion/ArsMagica2,
am2/spell/shapes/Binding.java, am2/items/ItemBoundHoe.java,
am2/items/ItemBoundBow.java, am2/items/ItemBindingCatalyst.java.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v048_cp2_binding_fidelity.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def replace_one(path, old, new):
    p=base/path
    s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:
        raise RuntimeError(f"CP2 unexpected {path}: {old[:100]!r}; occurrences={s.count(old)}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")

binding="common/spell/shape/Binding.java"
p=base/binding
s=p.read_text(encoding="utf-8")
a=s.index("        ItemStack focus = player.getOffhandItem();")
b=s.index("        ItemStack bound = new ItemStack(chosen);",a)
old=s[a:b]
required=("EclipseAltarConsumables.BINDING_TYPE_KEY",
          "AMItems.BOUND_SWORD.get()", "AMItems.BOUND_PICKAXE.get()",
          "AMItems.BOUND_AXE.get()", "AMItems.BOUND_HOE.get()",
          "AMItems.BOUND_BOW.get()")
if any(x not in old for x in required):
    raise RuntimeError("Binding catalyst selection has changed upstream")
s=s[:a]+"""        // Original AM2: the altar's catalyst, NOT an offhand item,
        // selects the bound tool. Never grant equipment from an uncrafted
        // spell or forged out-of-range catalyst type.
        if (!original.hasTag() || !original.getTag().contains(
                EclipseAltarConsumables.BINDING_TYPE_KEY, 3))
            return SpellCastResult.EFFECT_FAILED;
        int catalyst = original.getTag().getInt(EclipseAltarConsumables.BINDING_TYPE_KEY);
        Item chosen = switch (catalyst) {
            case 0 -> AMItems.BOUND_SWORD.get();
            case 1 -> AMItems.BOUND_PICKAXE.get();
            case 2 -> AMItems.BOUND_AXE.get();
            case 3 -> AMItems.BOUND_SHOVEL.get();
            case 4 -> AMItems.BOUND_HOE.get();
            case 5 -> AMItems.BOUND_BOW.get();
            case 6 -> AMItems.BOUND_SHIELD.get(); // restored extension
            default -> null;
        };
        if (chosen == null) return SpellCastResult.EFFECT_FAILED;
""" + s[b:]
p.write_text(s,encoding="utf-8")

tools="common/item/BoundTools.java"
replace_one(tools,
"import net.minecraft.world.item.*;",
"import net.minecraft.world.item.*;\n"
"import net.minecraft.world.item.context.UseOnContext;\n"
"import net.minecraft.world.InteractionResult;\n"
"import net.minecraft.world.item.enchantment.EnchantmentHelper;\n"
"import net.minecraft.world.item.enchantment.Enchantments;")
replace_one(tools,
"        /** Original ItemBoundHoe.onItemUseFinish, NOT a tilling callback. */\n"
"        @Override\n"
"        public ItemStack finishUsingItem(ItemStack stack, Level level, LivingEntity user) {\n"
"            if (!level.isClientSide()) BoundToolHandler.onBoundHoeFinished(stack, level, user);\n"
"            return super.finishUsingItem(stack, level, user);\n"
"        }",
"""        /**
         * AM2 ItemBoundHoe.onItemUse: additional spell activation only AFTER
         * an actually successful tilling operation; never on failed clicks.
         */
        @Override
        public InteractionResult useOn(UseOnContext context) {
            InteractionResult result = super.useOn(context);
            Player player = context.getPlayer();
            if (!context.getLevel().isClientSide() && result.consumesAction()
                    && player != null && !player.isShiftKeyDown())
                BoundToolHandler.onBoundHoeTilled(context.getItemInHand(), context, player);
            return result;
        }""")

# AM2 ItemBoundBow inherits ItemBow and does not conjure free ammunition.
# Use vanilla-arrow item creation (tipped/spectral included), retain the
# original bound spell on the fired arrow and obey Infinity/Creative rules.
replace_one(tools,
"""            if (!(shooter instanceof Player player)) return;
            int elapsed = getUseDuration(stack) - ticksRemaining;
            elapsed = ForgeEventFactory.onArrowLoose(stack, level, player, elapsed, true);
            if (elapsed < 0 || !EclipseBoundBowPower.canFire(elapsed)) return;
            float speed = EclipseBoundBowPower.velocity(elapsed);
            if (!level.isClientSide()) {
                Arrow arrow = new Arrow(level, player);
                arrow.shootFromRotation(player, player.getXRot(), player.getYRot(), 0f, speed, 1f);
                if (EclipseBoundBowPower.power(elapsed) >= 1f) arrow.setCritArrow(true);
                arrow.pickup = AbstractArrow.Pickup.CREATIVE_ONLY;
                BoundToolHandler.attachSpellToArrow(stack, arrow);
                level.addFreshEntity(arrow);
            }
            level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.ARROW_SHOOT,
                    SoundSource.PLAYERS, 1f, 1f + EclipseBoundBowPower.power(elapsed) * .5f);""",
"""            if (!(shooter instanceof Player player)) return;
            ItemStack ammo = player.getProjectile(stack);
            boolean hasInfinity = EnchantmentHelper.getItemEnchantmentLevel(
                    Enchantments.INFINITY_ARROWS, stack) > 0;
            boolean creative = player.getAbilities().instabuild;
            if (ammo.isEmpty() && !creative) return;
            if (ammo.isEmpty()) ammo = new ItemStack(Items.ARROW);
            boolean freeAmmo = creative || hasInfinity && ammo.is(Items.ARROW);
            int elapsed = getUseDuration(stack) - ticksRemaining;
            elapsed = ForgeEventFactory.onArrowLoose(stack, level, player, elapsed, !ammo.isEmpty());
            if (elapsed < 0 || !EclipseBoundBowPower.canFire(elapsed)) return;
            float speed = EclipseBoundBowPower.velocity(elapsed);
            if (!level.isClientSide()) {
                ArrowItem arrowItem = ammo.getItem() instanceof ArrowItem type
                        ? type : (ArrowItem) Items.ARROW;
                AbstractArrow arrow = arrowItem.createArrow(level, ammo, player);
                arrow.shootFromRotation(player, player.getXRot(), player.getYRot(), 0f, speed, 1f);
                if (EclipseBoundBowPower.power(elapsed) >= 1f) arrow.setCritArrow(true);
                int power = EnchantmentHelper.getItemEnchantmentLevel(Enchantments.POWER_ARROWS, stack);
                if (power > 0) arrow.setBaseDamage(arrow.getBaseDamage() + power * 0.5d + 0.5d);
                int punch = EnchantmentHelper.getItemEnchantmentLevel(Enchantments.PUNCH_ARROWS, stack);
                if (punch > 0) arrow.setKnockback(punch);
                if (EnchantmentHelper.getItemEnchantmentLevel(Enchantments.FLAMING_ARROWS, stack)>0)
                    arrow.setSecondsOnFire(100);
                if (freeAmmo) arrow.pickup = AbstractArrow.Pickup.CREATIVE_ONLY;
                BoundToolHandler.attachSpellToArrow(stack, arrow);
                level.addFreshEntity(arrow);
                if (!freeAmmo) {
                    ammo.shrink(1);
                    if (ammo.isEmpty()) player.getInventory().removeItem(ammo);
                }
            }
            level.playSound(null, player.getX(), player.getY(), player.getZ(), SoundEvents.ARROW_SHOOT,
                    SoundSource.PLAYERS, 1f, 1f + EclipseBoundBowPower.power(elapsed) * .5f);""")

# Call from HoeItem.useOn after successful interaction with the block.
handler="common/handler/BoundToolHandler.java"
replace_one(handler,
"    /** Original ItemBoundHoe.func_77654_b: trigger after item-use completion,",
"""    /** Post-success hoe tilling spell in the original 1.7.10 ItemBoundHoe. */
    public static void onBoundHoeTilled(ItemStack stack,
                                        net.minecraft.world.item.context.UseOnContext context,
                                        Player player) {
        if (!player.level().isClientSide() && stack.getItem() instanceof BoundTools.Hoe) {
            invokeAdditional(player, stack, new BlockHitResult(
                    context.getClickLocation(), context.getClickedFace(),
                    context.getClickedPos(), false));
        }
    }

    /** Original ItemBoundHoe.func_77654_b: trigger after item-use completion,""")

# Binding and Bow now require an original crafted type and real ammunition.
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.47")!=1:
    raise RuntimeError("CP2 requires v0.47 baseline")
props.write_text(s.replace("mod_version=1.5.0-restored.47",
                           "mod_version=1.5.0-restored.48"),encoding="utf-8")
print("PASS CP2: altar catalyst-only binding, post-tilling bound hoe, real bow ammo/enchants")
