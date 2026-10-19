package com.eclipse.item;

import com.eclipse.entity.BossKind;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tiers;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import java.util.List;

/** One registered, individual boss weapon per BossKind: each has two combat abilities.
 * The primary ability is applied on successful weapon strikes.
 * The right-click ability is server-side and has a cooldown.
 */
public final class BossBladeItem extends SwordItem {
    private final BossKind kind;

    public BossBladeItem(BossKind kind) {
        super(Tiers.NETHERITE, 4 + kind.tier, -2.4f,
                new Properties().stacksTo(1).fireResistant().rarity(net.minecraft.world.item.Rarity.EPIC));
        this.kind = kind;
    }

    @Override public boolean hurtEnemy(ItemStack stack, LivingEntity victim, LivingEntity wielder) {
        if (!wielder.level().isClientSide()) {
            switch (kind) {
                case BELL_KEEPER -> victim.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 80));
                case KAELOR -> victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 60, 1));
                case VEYRA -> victim.addEffect(new MobEffectInstance(MobEffects.POISON, 90));
                case NAERYS -> victim.addEffect(new MobEffectInstance(MobEffects.DIG_SLOWDOWN, 90));
                case ORMOG -> victim.setSecondsOnFire(5);
                case ILYR -> victim.addEffect(new MobEffectInstance(MobEffects.GLOWING, 120));
                case SOLMAREN -> victim.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 45));
                case AURETH -> victim.addEffect(new MobEffectInstance(MobEffects.WITHER, 65));
                case ISKAR -> victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 85, 2));
                case VELITH -> victim.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 105));
                case THAROS -> victim.addEffect(new MobEffectInstance(MobEffects.LEVITATION, 16));
                case MORVANE -> victim.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 100));
                case AURELIA -> { // distinct lifesteal: only after a successful hit
                    wielder.heal(2.0f);
                    victim.addEffect(new MobEffectInstance(MobEffects.POISON, 55));
                }
                case VARGUN -> {
                    victim.setSecondsOnFire(4);
                    victim.push(victim.getX()-wielder.getX(), 0.2, victim.getZ()-wielder.getZ());
                }
            }
        }
        return super.hurtEnemy(stack, victim, wielder);
    }

    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this)) return InteractionResultHolder.fail(stack);
        if (!level.isClientSide() && level instanceof ServerLevel server) {
            Vec3 forward = player.getLookAngle().multiply(1,0,1).normalize();
            double range = kind == BossKind.ILYR || kind == BossKind.THAROS ? 10.0 : 6.0;
            List<LivingEntity> targets = server.getEntitiesOfClass(LivingEntity.class,
                    player.getBoundingBox().inflate(range, 3, range),
                    e -> e != player && e.isAlive() && e instanceof Monster);
            int hits = 0;
            for (LivingEntity victim : targets) {
                Vec3 rel = victim.position().subtract(player.position()).multiply(1,0,1);
                double distance = rel.length();
                if (distance > range || distance < 0.001 || rel.normalize().dot(forward) < (kind == BossKind.VARGUN ? -0.1 : 0.25))
                    continue;
                if (victim.hurt(player.damageSources().playerAttack(player), (float)(4 + kind.tier))) {
                    hits++;
                    switch (kind) {
                        case BELL_KEEPER -> victim.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 150, 1));
                        case KAELOR -> victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 130, 2));
                        case VEYRA -> victim.addEffect(new MobEffectInstance(MobEffects.POISON, 160, 1));
                        case NAERYS -> { victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 130)); victim.push(0,0.7,0); }
                        case ORMOG -> victim.setSecondsOnFire(8);
                        case ILYR -> { victim.addEffect(new MobEffectInstance(MobEffects.GLOWING, 160)); victim.push(0,0.6,0); }
                        case SOLMAREN -> victim.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 110));
                        case AURETH -> victim.addEffect(new MobEffectInstance(MobEffects.WITHER, 120, 1));
                        case ISKAR -> victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 150, 3));
                        case VELITH -> victim.addEffect(new MobEffectInstance(MobEffects.CONFUSION, 180));
                        case THAROS -> victim.addEffect(new MobEffectInstance(MobEffects.LEVITATION, 35));
                        case MORVANE -> victim.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 150));
                        case AURELIA -> victim.addEffect(new MobEffectInstance(MobEffects.POISON, 100, 1));
                        case VARGUN -> { victim.setSecondsOnFire(8); victim.push(forward.x*1.4,0.4,forward.z*1.4); }
                    }
                }
            }
            if (kind == BossKind.AURELIA) {
                player.heal(Math.min(6.0f, hits * 1.5f));
                player.push(forward.x * 1.1, 0.12, forward.z * 1.1);
            } else if (kind == BossKind.VEYRA || kind == BossKind.SOLMAREN) {
                player.heal(2.0f + Math.min(4,hits));
            } else if (kind == BossKind.VELITH || kind == BossKind.MORVANE) {
                player.addEffect(new MobEffectInstance(MobEffects.INVISIBILITY, 70));
            } else if (kind == BossKind.NAERYS) {
                player.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 280));
            } else if (kind == BossKind.THAROS) {
                player.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 110, 1));
            } else if (kind == BossKind.ISKAR) {
                player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100));
            }
            server.sendParticles(kind == BossKind.VARGUN ? ParticleTypes.FLAME : ParticleTypes.ENCHANT,
                    player.getX(), player.getY()+1.2, player.getZ(), 65, 2.8,1.2,2.8,0.09);
            server.playSound(null, player.blockPosition(), SoundEvents.PLAYER_ATTACK_SWEEP, SoundSource.PLAYERS, 1.3f, 0.75f + kind.ordinal()*0.03f);
            player.getCooldowns().addCooldown(this, kind == BossKind.AURELIA ? 190 : 240);
            if (!player.getAbilities().instabuild) stack.hurtAndBreak(2, player, p -> p.broadcastBreakEvent(hand));
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());
    }
}
