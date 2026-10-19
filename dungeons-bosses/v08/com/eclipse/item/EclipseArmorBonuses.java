package com.eclipse.item;

import com.eclipse.EclipseMod;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Server-only set bonuses; requiring all four matching pieces prevents mixed sets exploiting bonuses. */
@Mod.EventBusSubscriber(modid = EclipseMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseArmorBonuses {
    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || event.player.level().isClientSide()
                || event.player.tickCount % 60 != 0) return;
        Player player = event.player;
        String set = null;
        for (EquipmentSlot slot : new EquipmentSlot[]{EquipmentSlot.HEAD,EquipmentSlot.CHEST,EquipmentSlot.LEGS,EquipmentSlot.FEET}) {
            ItemStack stack = player.getItemBySlot(slot);
            if (!(stack.getItem() instanceof EclipseArmorItem armor)) return;
            if (set == null) set = armor.family;
            else if (!set.equals(armor.family)) return;
        }
        if ("scarlet".equals(set)) player.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, 0, false, false));
        if ("ashchain".equals(set)) player.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 100, 0, false, false));
        if ("starfall".equals(set)) player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 270, 0, false, false));
    }
}
