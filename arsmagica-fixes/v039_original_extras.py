#!/usr/bin/env python3
"""MC ECLIPSE Ars Magica v0.39: restore named Flicker automation and Guardian relic gameplay.

Apply after the v0.36 overlay and v0.37-0.38 behavior fixes, before Gradle.
These systems are functional gameplay adaptations, not claims of 1:1 original
models, rideable Air Sled physics, or the original Flicker habitat GUI.
"""
from pathlib import Path
import json
import textwrap
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 arsmagica-fixes/v039_original_extras.py arsmagica-upstream")
root = Path(sys.argv[1])
base = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"

def write_new(rel, data):
    path = base / rel
    if path.exists():
        if path.read_text(encoding="utf-8") != data:
            raise RuntimeError("Existing source differs from requested addition: "+str(path))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data, encoding="utf-8")
    print("Created", rel)

def replace_one(path, before, after):
    text = path.read_text(encoding="utf-8")
    if text.count(before) != 1:
        raise RuntimeError(f"Source hook missing or repeated: {path}: {before[:90]!r}")
    path.write_text(text.replace(before, after, 1), encoding="utf-8")

write_new("common/block/flicker/EclipseFlickerExtraOperators.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.mana.EtheriumNetwork;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.FarmBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import java.util.List;

/** Safe, energy-gated gameplay equivalents of the ten missing original Flicker operators.
 *  Runs server-side, touches only loaded chunks and bounds all scanning and effects.
 */
public final class EclipseFlickerExtraOperators {
    private EclipseFlickerExtraOperators() {}

    public static boolean tick(Level level, BlockPos origin, int mode) {
        if (!(level instanceof ServerLevel server)) return false;
        return switch (mode) {
            case 3 -> butchery(server, origin);
            case 4 -> containment(server, origin);
            case 5 -> felledOak(server, origin);
            case 6 -> fishing(server, origin);
            case 7 -> flatLands(server, origin);
            case 8 -> gentleRains(server, origin);
            case 9 -> moonstoneAttractor(server, origin);
            case 10 -> naturesBounty(server, origin);
            case 11 -> packedEarth(server, origin);
            case 12 -> progeny(server, origin);
            default -> false;
        };
    }

    private static boolean energy(ServerLevel level, BlockPos origin, int cost) {
        return EtheriumNetwork.take(level, origin, cost) == cost;
    }

    private static boolean butchery(ServerLevel level, BlockPos origin) {
        for (Animal animal : level.getEntitiesOfClass(Animal.class, new AABB(origin).inflate(5),
                a -> a.isAlive() && !a.isBaby())) {
            if (!energy(level, origin, 15)) return false;
            animal.hurt(level.damageSources().magic(), 6.0f);
            return true;
        }
        return false;
    }

    private static boolean containment(ServerLevel level, BlockPos origin) {
        List<Monster> monsters = level.getEntitiesOfClass(Monster.class,
                new AABB(origin).inflate(7), Entity::isAlive);
        if (monsters.isEmpty() || !energy(level, origin, 7)) return false;
        Vec3 center = Vec3.atCenterOf(origin);
        for (Monster target : monsters) {
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 65, 2, false, false));
            Vec3 toward = center.subtract(target.position());
            if (toward.lengthSqr() > 0.01d)
                target.setDeltaMovement(target.getDeltaMovement().add(toward.normalize().scale(0.12)));
        }
        return true;
    }

    private static boolean felledOak(ServerLevel level, BlockPos origin) {
        for (BlockPos candidate : BlockPos.betweenClosed(origin.offset(-4, -2, -4),
                origin.offset(4, 4, 4))) {
            BlockPos at = candidate.immutable();
            if (!level.hasChunkAt(at) || !level.getBlockState(at).is(BlockTags.LOGS)) continue;
            if (!energy(level, origin, 12)) return false;
            return level.destroyBlock(at, true);
        }
        return false;
    }

    private static boolean fishing(ServerLevel level, BlockPos origin) {
        if (level.getGameTime() % 200 != 0) return false;
        boolean water = false;
        for (BlockPos candidate : BlockPos.betweenClosed(origin.offset(-2, -1, -2),
                origin.offset(2, 0, 2))) {
            if (level.hasChunkAt(candidate) && level.getFluidState(candidate).is(FluidTags.WATER)) {
                water = true;
                break;
            }
        }
        if (!water || !energy(level, origin, 24)) return false;
        Block.popResource(level, origin.above(),
                new ItemStack(level.random.nextInt(5) == 0 ? Items.SALMON : Items.COD));
        return true;
    }

    private static boolean flatLands(ServerLevel level, BlockPos origin) {
        for (BlockPos candidate : BlockPos.betweenClosed(origin.offset(-3, 1, -3),
                origin.offset(3, 2, 3))) {
            BlockPos at = candidate.immutable();
            if (!level.hasChunkAt(at)) continue;
            BlockState state = level.getBlockState(at);
            if (!state.is(Blocks.DIRT) && !state.is(Blocks.GRASS_BLOCK)) continue;
            if (!energy(level, origin, 16)) return false;
            return level.destroyBlock(at, true);
        }
        return false;
    }

    private static boolean gentleRains(ServerLevel level, BlockPos origin) {
        for (BlockPos candidate : BlockPos.betweenClosed(origin.offset(-4, -1, -4),
                origin.offset(4, 1, 4))) {
            BlockPos at = candidate.immutable();
            if (!level.hasChunkAt(at)) continue;
            BlockState state = level.getBlockState(at);
            if (state.is(Blocks.FARMLAND) && state.getValue(FarmBlock.MOISTURE) < 7) {
                if (!energy(level, origin, 5)) return false;
                return level.setBlock(at, state.setValue(FarmBlock.MOISTURE, 7), Block.UPDATE_ALL);
            }
            if (state.is(Blocks.FIRE)) {
                if (!energy(level, origin, 4)) return false;
                return level.removeBlock(at, false);
            }
        }
        return false;
    }

    private static boolean moonstoneAttractor(ServerLevel level, BlockPos origin) {
        List<ItemEntity> gems = level.getEntitiesOfClass(ItemEntity.class,
                new AABB(origin).inflate(7),
                item -> item.isAlive() && item.getItem().is(AMItems.MOONSTONE.get()));
        if (gems.isEmpty() || !energy(level, origin, 4)) return false;
        Vec3 center = Vec3.atCenterOf(origin.above());
        for (ItemEntity gem : gems) {
            Vec3 displacement = center.subtract(gem.position());
            if (displacement.lengthSqr() > 0.01d)
                gem.setDeltaMovement(gem.getDeltaMovement().add(displacement.normalize().scale(0.25d)));
        }
        return true;
    }

    private static boolean naturesBounty(ServerLevel level, BlockPos origin) {
        for (BlockPos candidate : BlockPos.betweenClosed(origin.offset(-4, -1, -4),
                origin.offset(4, 2, 4))) {
            BlockPos at = candidate.immutable();
            if (!level.hasChunkAt(at)) continue;
            BlockState state = level.getBlockState(at);
            if (!(state.getBlock() instanceof BonemealableBlock growable)) continue;
            if (!growable.isValidBonemealTarget(level, at, state, false)) continue;
            if (!energy(level, origin, 12)) return false;
            if (growable.isBonemealSuccess(level, level.random, at, state))
                growable.performBonemeal(level, level.random, at, state);
            return true;
        }
        return false;
    }

    private static boolean packedEarth(ServerLevel level, BlockPos origin) {
        for (BlockPos candidate : BlockPos.betweenClosed(origin.offset(-3, -1, -3),
                origin.offset(3, 0, 3))) {
            BlockPos at = candidate.immutable();
            if (!level.hasChunkAt(at)) continue;
            BlockState state = level.getBlockState(at);
            if (!state.is(Blocks.DIRT)) continue;
            if (!energy(level, origin, 8)) return false;
            return level.setBlock(at, Blocks.COARSE_DIRT.defaultBlockState(), Block.UPDATE_ALL);
        }
        return false;
    }

    private static boolean progeny(ServerLevel level, BlockPos origin) {
        if (level.getGameTime() % 240 != 0) return false;
        List<Animal> animals = level.getEntitiesOfClass(Animal.class,
                new AABB(origin).inflate(5), a -> a.isAlive() && !a.isBaby());
        if (animals.size() < 2 || animals.size() >= 12) return false;
        for (Animal a : animals) {
            for (Animal b : animals) {
                if (a == b || !a.canMate(b)) continue;
                if (!energy(level, origin, 45)) return false;
                a.setInLove(null);
                b.setInLove(null);
                a.spawnChildFromBreeding(level, b);
                return true;
            }
        }
        return false;
    }
}
""")

write_new("common/item/EclipseGuardianRelicItem.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Usable first-pass Guardian relics. IDs/drops are original, complex AM2
 *  rendering, equipment slots, Air Sled riding and passive modifiers remain TODO.
 */
public final class EclipseGuardianRelicItem extends Item {
    private final String relic;
    public EclipseGuardianRelicItem(String relic) {
        super(new Item.Properties().stacksTo(1).fireResistant());
        this.relic = relic;
    }
    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level,
                                List<Component> tooltip, TooltipFlag flags) {
        tooltip.add(Component.translatable("tooltip.arsmagicalegacy.relic.first_pass"));
        tooltip.add(Component.translatable("tooltip.arsmagicalegacy.relic." + relic));
    }
    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack item = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this)) return InteractionResultHolder.pass(item);
        if (!level.isClientSide()) {
            int cooldown = 200;
            switch (relic) {
                case "air_sled" -> {
                    player.addEffect(new MobEffectInstance(MobEffects.LEVITATION, 55, 0));
                    player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 220, 0));
                }
                case "water_orbs" ->
                    player.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 600, 0));
                case "fire_ears" ->
                    player.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 600, 0));
                case "earth_armor" ->
                    player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 240, 0));
                case "winter_arm" -> {
                    for (Monster monster : level.getEntitiesOfClass(Monster.class,
                            new AABB(player.blockPosition()).inflate(5), LivingEntity::isAlive)) {
                        monster.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 140, 3));
                    }
                }
                case "lightning_charm" -> {
                    HitResult hit = player.pick(24, 0.0f, false);
                    if (hit instanceof BlockHitResult blockHit && level instanceof ServerLevel server) {
                        var bolt = EntityType.LIGHTNING_BOLT.create(server);
                        if (bolt != null) {
                            bolt.moveTo(blockHit.getLocation());
                            server.addFreshEntity(bolt);
                        }
                    }
                    cooldown = 300;
                }
                case "nature_scythe" ->
                    player.addEffect(new MobEffectInstance(MobEffects.DIG_SPEED, 240, 2));
                case "life_ward" -> {
                    player.heal(8.0f);
                    player.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 240, 0));
                }
                case "arcane_spellbook" ->
                    player.addEffect(new MobEffectInstance(AMMobEffects.MANA_REGEN.get(), 360, 1));
                case "ender_boots" -> {
                    player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 260, 2));
                    player.addEffect(new MobEffectInstance(MobEffects.JUMP, 260, 1));
                }
                default -> { return InteractionResultHolder.pass(item); }
            }
            player.getCooldowns().addCooldown(this, cooldown);
        }
        return InteractionResultHolder.sidedSuccess(item, level.isClientSide());
    }
}
""")

write_new("common/entity/EclipseGuardianRelicDrops.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.entity;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.living.LivingDropsEvent;
import net.minecraftforge.registries.RegistryObject;

/** Original AM2 30% rare-roll and player-kill gating, actually wired to drops. */
public final class EclipseGuardianRelicDrops {
    private EclipseGuardianRelicDrops() {}

    public static void onDrops(LivingDropsEvent event) {
        LivingEntity defeated = event.getEntity();
        if (defeated.level().isClientSide()) return;
        String guardian;
        RegistryObject<? extends Item> relic;
        if (defeated.getType() == AMEntities.AIR_GUARDIAN.get()) {
            guardian = "air"; relic = AMItems.AIR_SLED;
        } else if (defeated.getType() == AMEntities.WATER_GUARDIAN.get()) {
            guardian = "water"; relic = AMItems.WATER_ORBS;
        } else if (defeated.getType() == AMEntities.FIRE_GUARDIAN.get()) {
            guardian = "fire"; relic = AMItems.FIRE_EARS;
        } else if (defeated.getType() == AMEntities.EARTH_GUARDIAN.get()) {
            guardian = "earth"; relic = AMItems.EARTH_ARMOR;
        } else if (defeated.getType() == AMEntities.ICE_GUARDIAN.get()) {
            guardian = "ice"; relic = AMItems.WINTER_ARM;
        } else if (defeated.getType() == AMEntities.LIGHTNING_GUARDIAN.get()) {
            guardian = "lightning"; relic = AMItems.LIGHTNING_CHARM;
        } else if (defeated.getType() == AMEntities.NATURE_GUARDIAN.get()) {
            guardian = "nature"; relic = AMItems.NATURE_SCYTHE;
        } else if (defeated.getType() == AMEntities.LIFE_GUARDIAN.get()) {
            guardian = "life"; relic = AMItems.LIFE_WARD;
        } else if (defeated.getType() == AMEntities.ARCANE_GUARDIAN.get()) {
            guardian = "arcane"; relic = AMItems.ARCANE_SPELLBOOK;
        } else if (defeated.getType() == AMEntities.ENDER_GUARDIAN.get()) {
            guardian = "ender"; relic = AMItems.ENDER_BOOTS;
        } else return;

        boolean playerKill = event.getSource().getEntity() instanceof Player;
        int roll = defeated.getRandom().nextInt(10);
        if (EclipseGuardianRareLootRules.dropsRare(guardian, roll, playerKill)) {
            event.getDrops().add(new ItemEntity(defeated.level(), defeated.getX(),
                    defeated.getY() + 0.5d, defeated.getZ(), new ItemStack(relic.get())));
        }
    }
}
""")

write_new("common/item/EclipseMagicBroomItem.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.items.IItemHandler;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Broom automation first pass: mark chest with right-click, collect dropped
 *  items near its carrier into that inventory while the item is carried.
 *  It is NOT a rideable broom and does not summon the original roaming entity.
 */
public final class EclipseMagicBroomItem extends Item {
    private static final String POS = "am2_broom_chest";
    private static final String DIM = "am2_broom_dimension";
    private static final String ENABLED = "am2_broom_enabled";
    public EclipseMagicBroomItem() { super(new Item.Properties().stacksTo(1)); }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level,
                                List<Component> tooltip, TooltipFlag flags) {
        CompoundTag data = stack.getTag();
        if (data != null && data.contains(POS))
            tooltip.add(Component.literal("Marked chest: " + BlockPos.of(data.getLong(POS)).toShortString()));
        tooltip.add(Component.literal("Use on a chest to link; right-click air to enable/disable pickup."));
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level world = context.getLevel();
        BlockEntity tile = world.getBlockEntity(context.getClickedPos());
        if (tile == null || !tile.getCapability(ForgeCapabilities.ITEM_HANDLER).isPresent())
            return InteractionResult.PASS;
        if (!world.isClientSide()) {
            CompoundTag data = context.getItemInHand().getOrCreateTag();
            data.putLong(POS, context.getClickedPos().asLong());
            data.putString(DIM, world.dimension().location().toString());
            data.putBoolean(ENABLED, true);
            if (context.getPlayer() != null)
                context.getPlayer().displayClientMessage(Component.literal("Magic Broom linked to chest"), true);
        }
        return InteractionResult.sidedSuccess(world.isClientSide());
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level world, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (!world.isClientSide()) {
            CompoundTag data = stack.getOrCreateTag();
            boolean next = !data.getBoolean(ENABLED);
            data.putBoolean(ENABLED, next);
            player.displayClientMessage(Component.literal("Magic Broom: "+(next?"ON":"OFF")), true);
        }
        return InteractionResultHolder.sidedSuccess(stack, world.isClientSide());
    }

    @Override
    public void inventoryTick(ItemStack stack, Level world, Entity entity, int slot, boolean selected) {
        if (world.isClientSide() || !(entity instanceof Player player) || world.getGameTime() % 40 != 0)
            return;
        CompoundTag data = stack.getTag();
        if (data == null || !data.getBoolean(ENABLED) || !data.contains(POS)) return;
        if (!world.dimension().location().toString().equals(data.getString(DIM))) return;
        BlockPos at = BlockPos.of(data.getLong(POS));
        if (!world.hasChunkAt(at) || at.distSqr(player.blockPosition()) > 24 * 24) return;
        BlockEntity tile = world.getBlockEntity(at);
        if (tile == null) return;
        IItemHandler handler = tile.getCapability(ForgeCapabilities.ITEM_HANDLER).orElse(null);
        if (handler == null) return;
        for (ItemEntity item : world.getEntitiesOfClass(ItemEntity.class,
                new AABB(player.blockPosition()).inflate(8), ItemEntity::isAlive)) {
            ItemStack remaining = item.getItem().copy();
            for (int i = 0; i < handler.getSlots() && !remaining.isEmpty(); i++)
                remaining = handler.insertItem(i, remaining, false);
            if (remaining.getCount() != item.getItem().getCount()) {
                if (remaining.isEmpty()) item.discard();
                else item.setItem(remaining);
                return; // one picked-up stack per cycle; no duplicate insertion
            }
        }
    }
}
""")

focus = base / "common/item/FlickerFocusItem.java"
habitat = base / "common/block/flicker/FlickerHabitatBlockEntity.java"
replace_one(focus,
    'public static final String[] NAMES = {"item_transport", "light", "interdiction"};',
    'public static final String[] NAMES = {"item_transport", "light", "interdiction", '
    '"butchery", "containment", "felled_oak", "fishing", "flat_lands", "gentle_rains", '
    '"moonstone_attractor", "natures_bounty", "packed_earth", "progeny"};')
replace_one(habitat,
    "if (next < 0 || next > 2 || next == operatorMode) return;",
    "if (next < 0 || next >= com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem.NAMES.length || next == operatorMode) return;")
replace_one(habitat,
    "operatorMode = Math.max(0, Math.min(2, tag.getInt(\"eclipse_flicker_mode\")));",
    "operatorMode = Math.max(0, Math.min(com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem.NAMES.length - 1, tag.getInt(\"eclipse_flicker_mode\")));")
replace_one(habitat,
    "        Endpoint source = inventory(level,pos,null);",
    "        if (block.operatorMode >= 3) {\n"
    "            if (EclipseFlickerExtraOperators.tick(level, pos, block.operatorMode)) block.setChanged();\n"
    "            return;\n        }\n"
    "        Endpoint source = inventory(level,pos,null);")

items = base / "common/init/AMItems.java"
item_lines = [
    ("AIR_SLED","air_sled"), ("WATER_ORBS","water_orbs"),
    ("FIRE_EARS","fire_ears"), ("EARTH_ARMOR","earth_armor"),
    ("WINTER_ARM","winter_arm"), ("LIGHTNING_CHARM","lightning_charm"),
    ("NATURE_SCYTHE","nature_scythe"), ("LIFE_WARD","life_ward"),
    ("ARCANE_SPELLBOOK","arcane_spellbook"), ("ENDER_BOOTS","ender_boots"),
]
item_anchor = '    RegistryObject<BlockItem>                    BLACK_AUREM                      = registerBlockItem64(AMBlocks.BLACK_AUREM);'
item_declarations = "\n".join(
    f'    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseGuardianRelicItem> {key} = ITEMS.register("{name}", () -> new com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseGuardianRelicItem("{name}"));'
    for key, name in item_lines
)
item_declarations += '\n    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseMagicBroomItem> MAGIC_BROOM = ITEMS.register("magic_broom", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseMagicBroomItem::new);'
replace_one(items,item_anchor,item_anchor+"\n"+item_declarations)
handler = base / "common/handler/EventHandler.java"
replace_one(handler,
    "        EffectHandler.init(forgeBus);",
    "        EffectHandler.init(forgeBus);\n"
    "        forgeBus.addListener(com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseGuardianRelicDrops::onDrops);")

textures = {
  "air_sled":"minecraft:item/feather", "water_orbs":"minecraft:item/heart_of_the_sea",
  "fire_ears":"minecraft:item/blaze_powder", "earth_armor":"minecraft:item/iron_chestplate",
  "winter_arm":"minecraft:item/snowball", "lightning_charm":"minecraft:item/amethyst_shard",
  "nature_scythe":"minecraft:item/iron_hoe", "life_ward":"minecraft:item/golden_apple",
  "arcane_spellbook":"minecraft:item/enchanted_book", "ender_boots":"minecraft:item/ender_pearl",
  "magic_broom":"minecraft:item/stick"
}
resource_root = root / "src/main/resources/assets/arsmagicalegacy"
model_root = resource_root / "models/item"
model_root.mkdir(parents=True, exist_ok=True)
for name, vanilla_texture in textures.items():
    f = model_root / (name+".json")
    if f.exists():
        raise RuntimeError("A relic item model already exists: "+str(f))
    f.write_text(json.dumps({"parent":"minecraft:item/generated",
                             "textures":{"layer0":vanilla_texture}},indent=2)+"\n",encoding="utf-8")

lang = root / "src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
language = json.loads(lang.read_text(encoding="utf-8"))
names = {
 "air_sled":"Air Sled", "water_orbs":"Water Orbs", "fire_ears":"Fire Ears",
 "earth_armor":"Earth Armor", "winter_arm":"Winter Arm", "lightning_charm":"Lightning Charm",
 "nature_scythe":"Nature Scythe", "life_ward":"Life Ward",
 "arcane_spellbook":"Arcane Spellbook", "ender_boots":"Ender Boots", "magic_broom":"Magic Broom"
}
for id, label in names.items():
    language["item.arsmagicalegacy."+id] = label
for id in ["item_transport","light","interdiction","butchery","containment","felled_oak",
           "fishing","flat_lands","gentle_rains","moonstone_attractor","natures_bounty",
           "packed_earth","progeny"]:
    language["message.arsmagicalegacy.flicker_mode."+id] = id.replace("_"," ").title()
language["tooltip.arsmagicalegacy.relic.first_pass"] = "Original Guardian relic: first-pass usable ability; press use."
for id,label in names.items():
    language["tooltip.arsmagicalegacy.relic."+id] = "Power of "+label+" (right-click; cooldown)."
lang.write_text(json.dumps(language,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

gradle = root / "gradle.properties"
txt = gradle.read_text(encoding="utf-8")
previous = "mod_version=1.5.0-restored.38"
if txt.count(previous) != 1:
    raise RuntimeError("Cannot set v0.39 from expected v0.38 build")
gradle.write_text(txt.replace(previous,"mod_version=1.5.0-restored.39.1",1),encoding="utf-8")
print("Applied original feature restoration v0.39.1: 13 Flicker modes, 10 guardian relics, broom auto-collector.")
