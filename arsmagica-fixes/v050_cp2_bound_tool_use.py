#!/usr/bin/env python3
"""v0.50 CP2: restore original Bound Pickaxe/Axe/Shovel right-click spells.

Original AM2 sources:
Mithion/ArsMagica2 ItemBoundPickaxe.java, ItemBoundAxe.java,
ItemBoundShovel.java: onItemRightClick casts the part following Binding
at the ray-traced block or living target, up to four blocks away.
"""
from pathlib import Path
import sys
if len(sys.argv) != 2: raise SystemExit("Usage: v050_cp2_bound_tool_use.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

p=base/"common/item/BoundTools.java"
source=p.read_text(encoding="utf-8")
for name,ancestor,signature in (
    ("Pickaxe","PickaxeItem","super(Tiers.DIAMOND, 1, -2.8f, property());"),
    ("Axe","AxeItem","super(Tiers.DIAMOND, 5, -3.0f, property());"),
    ("Shovel","ShovelItem","super(Tiers.DIAMOND, 1.5f, -3.0f, property());"),
):
    anchor=(f"    public static final class {name} extends {ancestor} {{\n"
            f"        public {name}() {{ {signature} }}")
    if source.count(anchor)!=1:
        raise RuntimeError(f"CP2 {name} class unexpectedly changed")
    addition="""

        /** Original AM2: cast the bound spell by right-clicking a block or mob. */
        @Override
        public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
            ItemStack held = player.getItemInHand(hand);
            if (BoundToolHandler.onBoundToolRightClick(held, level, player))
                return InteractionResultHolder.success(held);
            return InteractionResultHolder.pass(held);
        }
"""
    source=source.replace(anchor,anchor+addition,1)
p.write_text(source,encoding="utf-8")

p=base/"common/handler/BoundToolHandler.java"
source=p.read_text(encoding="utf-8")
anchor="    /** Call only from DiggerItem.mineBlock, after successful block destruction. */"
if source.count(anchor)!=1: raise RuntimeError("CP2 mining handler anchor changed")
addition="""    /**
     * Original AM2 ItemBound(Pickaxe|Axe|Shovel).onItemRightClick:
     * cast at the ray-traced BLOCK or LIVING ENTITY, at most four blocks away.
     * No action on miss, no second cast from hand swapping, no unbinding by
     * accident (sneak-right-click remains reserved for the spell restore).
     * SpellHelper invokes only components AFTER the Binding shape.
     */
    public static boolean onBoundToolRightClick(ItemStack stack, Level level, Player player) {
        if (level.isClientSide() || player.isShiftKeyDown()
                || !(stack.getItem() instanceof BoundTools.Pickaxe
                  || stack.getItem() instanceof BoundTools.Axe
                  || stack.getItem() instanceof BoundTools.Shovel)
                || restoreStack(stack).isEmpty()) return false;
        Vec3 eye = player.getEyePosition(1f);
        Vec3 look = player.getViewVector(1f);
        Vec3 end = eye.add(look.scale(4d));
        HitResult blockHit = player.pick(4d, 1f, false);
        double maxDistance2 = blockHit.getType() == HitResult.Type.MISS
                ? 16d : eye.distanceToSqr(blockHit.getLocation());
        EntityHitResult entityHit = net.minecraft.world.entity.projectile.ProjectileUtil.getEntityHitResult(
                level, player, eye, end,
                player.getBoundingBox().expandTowards(look.scale(4d)).inflate(1d),
                candidate -> candidate != player && candidate instanceof LivingEntity
                        && candidate.isPickable(), (float) maxDistance2);
        HitResult hit = entityHit != null ? entityHit : blockHit;
        if (hit.getType() == HitResult.Type.MISS) return false;
        invokeAdditional(player, stack, hit);
        return true;
    }

"""
source=source.replace(anchor,addition+anchor,1)
p.write_text(source,encoding="utf-8")

props=root/"gradle.properties"
text=props.read_text(encoding="utf-8")
if text.count("mod_version=1.5.0-restored.49")!=1:
    raise RuntimeError("v0.50 requires v0.49 baseline")
props.write_text(text.replace("mod_version=1.5.0-restored.49",
                             "mod_version=1.5.0-restored.50"),encoding="utf-8")
print("PASS CP2: original pickaxe/axe/shovel right-click casting restored")
