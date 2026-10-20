#!/usr/bin/env python3
"""v0.43: restore safe Place Block / Recall and durable Altar spellcrafting.

Run after all v0.42 patches against the official 1.20.1 upstream checkout.
All transformations require known source anchors; fail loudly on upstream drift.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: v043_place_recall_altar.py arsmagica-upstream")
root = Path(sys.argv[1])
base = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def replace_one(path, before, after):
    original = path.read_text(encoding="utf-8")
    count = original.count(before)
    if count != 1:
        if "consumeTick()" in before and "void consumeTick()" in original:
            from_idx = original.index("    void consumeTick() {")
            to_idx = original.find("    private void sync()", from_idx)
            print("ACTUAL v0.43 altar consumeTick():\\n" + original[from_idx:to_idx], file=sys.stderr)
        raise RuntimeError(f"v0.43 source anchor mismatch: {path}, count={count}: {before[:120]!r}")
    path.write_text(original.replace(before, after, 1), encoding="utf-8")

def replace_component(name, expected_markers, source):
    path = base / "common/spell/component" / (name + ".java")
    original = path.read_text(encoding="utf-8")
    for marker in expected_markers:
        if marker not in original:
            raise RuntimeError(f"Unexpected upstream {name} source: {marker!r}")
    path.write_text(source, encoding="utf-8")

replace_component("PlaceBlock",
    ["class PlaceBlock extends AbstractComponent", "inv.findSlotMatchingItem(itemStack)",
     "level.setBlock(pos, block.defaultBlockState(), Block.UPDATE_ALL)"],
    "package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;\n\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;\nimport net.minecraft.core.BlockPos;\nimport net.minecraft.resources.ResourceLocation;\nimport net.minecraft.world.InteractionHand;\nimport net.minecraft.world.InteractionResult;\nimport net.minecraft.world.entity.Entity;\nimport net.minecraft.world.entity.LivingEntity;\nimport net.minecraft.world.entity.player.Player;\nimport net.minecraft.world.item.BlockItem;\nimport net.minecraft.world.item.ItemStack;\nimport net.minecraft.world.item.Items;\nimport net.minecraft.world.item.context.BlockPlaceContext;\nimport net.minecraft.world.level.Level;\nimport net.minecraft.world.level.block.Block;\nimport net.minecraft.world.level.block.Blocks;\nimport net.minecraft.world.level.block.state.BlockState;\nimport net.minecraft.world.phys.BlockHitResult;\nimport net.minecraft.world.phys.EntityHitResult;\nimport net.minecraftforge.registries.ForgeRegistries;\nimport org.jetbrains.annotations.Nullable;\n\nimport java.util.List;\n\n/** Original AM2 Place Block: sneak to imprint a block type on the spell, then\n * place matching blocks from the caster's inventory. Uses the actual BlockItem\n * placement pipeline: world/permission checks, orientation, waterlogging,\n * block-entity data, Forge place events and normal survival item consumption.\n */\npublic class PlaceBlock extends AbstractComponent {\n    private static final String KEY = ArsMagicaAPI.MOD_ID + \":place_block_id\";\n\n    @Override\n    public SpellCastResult invoke(ISpell spell, LivingEntity caster,\n                                  @Nullable Entity directEntity, Level level,\n                                  List<ISpellModifier> modifiers, EntityHitResult target,\n                                  int index, int ticksUsed) {\n        return SpellCastResult.EFFECT_FAILED;\n    }\n\n    @Override\n    public SpellCastResult invoke(ISpell spell, LivingEntity caster,\n                                  @Nullable Entity directEntity, Level level,\n                                  List<ISpellModifier> modifiers, BlockHitResult target,\n                                  int index, int ticksUsed) {\n        if (!(caster instanceof Player player)) return SpellCastResult.EFFECT_FAILED;\n        ItemStack spellItem = ArsMagicaAPI.get().getSpellHelper().getSpellItemStackFromEntity(player);\n        if (spellItem.isEmpty()) return SpellCastResult.EFFECT_FAILED;\n\n        BlockPos hit = target.getBlockPos();\n        if (!level.hasChunkAt(hit)) return SpellCastResult.EFFECT_FAILED;\n\n        if (player.isShiftKeyDown()) {\n            BlockState source = level.getBlockState(hit);\n            if (source.isAir() || source.getBlock().asItem() == Items.AIR\n                    || !(source.getBlock().asItem() instanceof BlockItem))\n                return SpellCastResult.EFFECT_FAILED;\n            ResourceLocation id = ForgeRegistries.BLOCKS.getKey(source.getBlock());\n            if (id == null) return SpellCastResult.EFFECT_FAILED;\n            if (!level.isClientSide())\n                spellItem.getOrCreateTag().putString(KEY, id.toString());\n            return SpellCastResult.SUCCESS;\n        }\n\n        String encoded = spellItem.getOrCreateTag().getString(KEY);\n        ResourceLocation id = ResourceLocation.tryParse(encoded);\n        if (id == null || !ForgeRegistries.BLOCKS.containsKey(id))\n            return SpellCastResult.EFFECT_FAILED;\n        Block block = ForgeRegistries.BLOCKS.getValue(id);\n        if (block == null || block == Blocks.AIR || !(block.asItem() instanceof BlockItem blockItem))\n            return SpellCastResult.EFFECT_FAILED;\n\n        // The placement context may move to the neighbouring position. Never\n        // make the spell load a different chunk implicitly.\n        if (!level.hasChunkAt(hit.relative(target.getDirection())))\n            return SpellCastResult.EFFECT_FAILED;\n        ItemStack material = ItemStack.EMPTY;\n        if (player.isCreative()) {\n            material = new ItemStack(block);\n        } else {\n            for (ItemStack inventoryStack : player.getInventory().items) {\n                if (!inventoryStack.isEmpty() && inventoryStack.getItem() == block.asItem()) {\n                    material = inventoryStack;\n                    break;\n                }\n            }\n        }\n        if (material.isEmpty()) return SpellCastResult.EFFECT_FAILED;\n        if (level.isClientSide()) return SpellCastResult.SUCCESS;\n\n        // Do not call Level#setBlock or shrink a copy: BlockItem#place applies\n        // normal placement checks and consumes the *real* inventory stack.\n        BlockPlaceContext context = new BlockPlaceContext(\n                player, InteractionHand.MAIN_HAND, material, target);\n        InteractionResult result = blockItem.place(context);\n        return result.consumesAction() ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;\n    }\n}\n")

replace_component("Recall",
    ["class Recall extends AbstractComponent", "private static boolean performRecall(",
     "target.moveTo(tag.getInt(X) + 0.5f", "tag.putString(DIMENSION"],
    "package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;\n\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;\nimport com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;\nimport com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects;\nimport net.minecraft.core.BlockPos;\nimport net.minecraft.nbt.CompoundTag;\nimport net.minecraft.nbt.Tag;\nimport net.minecraft.server.level.ServerPlayer;\nimport net.minecraft.tags.FluidTags;\nimport net.minecraft.world.entity.Entity;\nimport net.minecraft.world.entity.LivingEntity;\nimport net.minecraft.world.item.ItemStack;\nimport net.minecraft.world.level.Level;\nimport net.minecraft.world.phys.AABB;\nimport net.minecraft.world.phys.BlockHitResult;\nimport net.minecraft.world.phys.EntityHitResult;\nimport org.jetbrains.annotations.Nullable;\n\nimport java.util.List;\n\n/** AM2 Recall: sneak-cast on a block to bind the spell, then recall targets\n * in the same dimension. Persisted legacy NBT keys are unchanged.\n * Blocked / unloaded / hazardous destinations fail rather than suffocating.\n */\npublic class Recall extends AbstractComponent {\n    private static final String X = ArsMagicaAPI.MOD_ID + \":recall_pos_x\";\n    private static final String Y = ArsMagicaAPI.MOD_ID + \":recall_pos_y\";\n    private static final String Z = ArsMagicaAPI.MOD_ID + \":recall_pos_z\";\n    private static final String DIMENSION = ArsMagicaAPI.MOD_ID + \":recall_dimension\";\n\n    private static boolean destinationSafe(Entity entity, Level level, BlockPos pos) {\n        if (pos.getY() < level.getMinBuildHeight()\n                || pos.getY() + entity.getBbHeight() >= level.getMaxBuildHeight())\n            return false;\n        if (!level.hasChunkAt(pos) || !level.hasChunkAt(pos.above())\n                || !level.getWorldBorder().isWithinBounds(pos))\n            return false;\n        if (level.getFluidState(pos).is(FluidTags.LAVA)\n                || level.getFluidState(pos.above()).is(FluidTags.LAVA))\n            return false;\n        double x = pos.getX() + 0.5d, y = pos.getY(), z = pos.getZ() + 0.5d;\n        AABB destination = entity.getBoundingBox().move(\n                x - entity.getX(), y - entity.getY(), z - entity.getZ());\n        return level.noCollision(entity, destination);\n    }\n\n    private static boolean performRecall(Entity entity, Level level, CompoundTag data) {\n        if (!data.contains(DIMENSION, Tag.TAG_STRING)\n                || !data.getString(DIMENSION).equals(level.dimension().location().toString())\n                || !data.contains(X, Tag.TAG_INT)\n                || !data.contains(Y, Tag.TAG_INT)\n                || !data.contains(Z, Tag.TAG_INT))\n            return false;\n        BlockPos destination = new BlockPos(data.getInt(X), data.getInt(Y), data.getInt(Z));\n        if (!destinationSafe(entity, level, destination)) return false;\n        if (level.isClientSide()) return true;\n        double x = destination.getX() + 0.5d;\n        double y = destination.getY();\n        double z = destination.getZ() + 0.5d;\n        if (entity instanceof ServerPlayer player)\n            player.connection.teleport(x, y, z, player.getYRot(), player.getXRot());\n        else\n            entity.teleportTo(x, y, z);\n        entity.fallDistance = 0;\n        return true;\n    }\n\n    @Override\n    public SpellCastResult invoke(ISpell spell, LivingEntity caster,\n                                  @Nullable Entity directEntity, Level level,\n                                  List<ISpellModifier> modifiers, EntityHitResult target,\n                                  int index, int ticksUsed) {\n        Entity victim = target.getEntity();\n        if (caster.hasEffect(AMMobEffects.ASTRAL_DISTORTION.get())\n                || victim instanceof LivingEntity living\n                    && living.hasEffect(AMMobEffects.ASTRAL_DISTORTION.get()))\n            return SpellCastResult.EFFECT_FAILED;\n        ItemStack stack = ArsMagicaAPI.get().getSpellHelper().getSpellItemStackFromEntity(caster);\n        if (stack.isEmpty() || !stack.hasTag()) return SpellCastResult.EFFECT_FAILED;\n        return performRecall(victim, level, stack.getTag())\n                ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;\n    }\n\n    @Override\n    public SpellCastResult invoke(ISpell spell, LivingEntity caster,\n                                  @Nullable Entity directEntity, Level level,\n                                  List<ISpellModifier> modifiers, BlockHitResult target,\n                                  int index, int ticksUsed) {\n        if (!caster.isShiftKeyDown() || caster.hasEffect(AMMobEffects.ASTRAL_DISTORTION.get()))\n            return SpellCastResult.EFFECT_FAILED;\n        ItemStack stack = ArsMagicaAPI.get().getSpellHelper().getSpellItemStackFromEntity(caster);\n        if (stack.isEmpty()) return SpellCastResult.EFFECT_FAILED;\n        BlockPos hit = target.getBlockPos();\n        if (!level.hasChunkAt(hit)) return SpellCastResult.EFFECT_FAILED;\n        BlockPos mark = level.getBlockState(hit).isSolidRender(level, hit)\n                ? hit.relative(target.getDirection()) : hit;\n        if (!destinationSafe(caster, level, mark)) return SpellCastResult.EFFECT_FAILED;\n        if (!level.isClientSide()) {\n            CompoundTag tag = stack.getOrCreateTag();\n            tag.putInt(X, mark.getX());\n            tag.putInt(Y, mark.getY());\n            tag.putInt(Z, mark.getZ());\n            tag.putString(DIMENSION, level.dimension().location().toString());\n        }\n        return SpellCastResult.SUCCESS;\n    }\n}\n")

altar = base / "common/block/altar/AltarCoreBlockEntity.java"
replace_one(altar,
    '    public static final String REQUIRED_POWER_KEY = ArsMagicaAPI.MOD_ID + ":required_power_key";',
    '    public static final String REQUIRED_POWER_KEY = ArsMagicaAPI.MOD_ID + ":required_power_key";\n'
    '    public static final String CRAFTING_KEY = ArsMagicaAPI.MOD_ID + ":is_crafting";')
replace_one(altar,
    "        requiredPower = pTag.getInt(REQUIRED_POWER_KEY);",
    "        requiredPower = pTag.getInt(REQUIRED_POWER_KEY);\n"
    "        isCrafting = pTag.getBoolean(CRAFTING_KEY);")
# Persist the fields that load() already reads. Previously progress with a
# fully consumed ingredient was not saved at all, and the final output could
# be lost or the recipe restarted after a server restart.
replace_one(altar,
    "        if (camoState != null) {\n"
    "            tag.put(CAMO_KEY,",
    "        tag.putBoolean(CRAFTING_KEY, isCrafting);\n"
    "        tag.putInt(ALTAR_POWER_KEY, powerLevel);\n"
    "        tag.putInt(REQUIRED_POWER_KEY, requiredPower);\n"
    "        if (camoState != null) {\n"
    "            tag.put(CAMO_KEY,")
replace_one(altar,
    "    void consumeTick() {\n"
    "        Level level = getLevel();\n"
    "        if (level == null) return;\n"
    "        if (recipe != null && recipe.isEmpty()) {\n"
    "            if (isCrafting) {\n"
    "                finishRecipe();\n"
    "                recipe = null;\n"
    "                isCrafting = false;\n"
    "            }\n"
    "        } else {\n"
    "            if (getRecipe() == null) return;\n"
    "            isCrafting = true;\n"
    "            BlockPos blockPos = getBlockPos();\n"
    "            Optional.ofNullable(recipe.poll())\n"
    "                    .map(ingredient -> ingredient.consume(level, blockPos))\n"
    "                    .ifPresent(ingredient -> {\n"
    "                        recipe.offerFirst(ingredient);\n"
    "                        sync();\n"
    "                        setChanged();\n"
    "                    });\n"
    "        }\n"
    "    }",
    "    void consumeTick() {\n"
    "        Level level = getLevel();\n"
    "        if (level == null || level.isClientSide()) return;\n"
    "        // A saved empty queue with isCrafting=true is a completed ritual.\n"
    "        // Finish it before getRecipe() could regenerate the full recipe.\n"
    "        if (recipe != null && recipe.isEmpty() && isCrafting) {\n"
    "            finishRecipe();\n"
    "            recipe = null;\n"
    "            isCrafting = false;\n"
    "            sync();\n"
    "            setChanged();\n"
    "            return;\n"
    "        }\n"
    "        if (getRecipe() == null) return;\n"
    "        isCrafting = true;\n"
    "        BlockPos blockPos = getBlockPos();\n"
    "        ISpellIngredient next = recipe.poll();\n"
    "        if (next == null) return;\n"
    "        ISpellIngredient remaining = next.consume(level, blockPos);\n"
    "        if (remaining != null) recipe.offerFirst(remaining);\n"
    "        // Always persist the queue, including the ingredient-complete case.\n"
    "        // That case used to omit both dirty-marking and client sync.\n"
    "        sync();\n"
    "        setChanged();\n"
    "        if (recipe.isEmpty()) {\n"
    "            finishRecipe();\n"
    "            recipe = null;\n"
    "            isCrafting = false;\n"
    "            sync();\n"
    "            setChanged();\n"
    "        }\n"
    "    }")
replace_one(altar,
    "    public Queue<ISpellIngredient> getRecipe() {\n"
    "        if (recipe == null || recipe.isEmpty()) {",
    "    public Queue<ISpellIngredient> getRecipe() {\n"
    "        if (recipe == null || (!isCrafting && recipe.isEmpty())) {")
props = root / "gradle.properties"
replace_one(props, "mod_version=1.5.0-restored.42", "mod_version=1.5.0-restored.43")
print("PASS v0.43: genuine inventory-based BlockItem placement, safe persisted Recall, saved ritual progress")
