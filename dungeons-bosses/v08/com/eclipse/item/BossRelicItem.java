package com.eclipse.item;

import com.eclipse.entity.BossKind;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Activated one-of-a-kind boss relic. An intentional alternative to generic, inert items. */
public final class BossRelicItem extends Item {
    private final BossKind kind;
    public BossRelicItem(BossKind kind) {
        super(new Properties().stacksTo(1).fireResistant().rarity(net.minecraft.world.item.Rarity.EPIC));
        this.kind = kind;
    }

    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this)) return InteractionResultHolder.fail(stack);
        if (level instanceof ServerLevel) {
            switch (kind) {
                case BELL_KEEPER -> player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 280));
                case KAELOR -> player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 260));
                case VEYRA -> player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 220, 1));
                case NAERYS -> player.addEffect(new MobEffectInstance(MobEffects.DOLPHINS_GRACE, 350));
                case ORMOG -> player.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 600));
                case ILYR -> player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 700));
                case SOLMAREN -> player.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 400, 1));
                case AURETH -> player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_BOOST, 260, 1));
                case ISKAR -> player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 240, 1));
                case VELITH -> player.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 240));
                case THAROS -> player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 300, 2));
                case MORVANE -> player.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 480));
                case AURELIA -> {
                    player.heal(6.0f);
                    player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 150, 1));
                }
                case VARGUN -> {
                    player.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 500));
                    player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 160));
                }
            }
            player.getCooldowns().addCooldown(this, 600);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());
    }
}
