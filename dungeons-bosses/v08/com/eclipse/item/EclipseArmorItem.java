package com.eclipse.item;

import com.eclipse.EclipseMod;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterials;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;

/** Three independent visual armor families, each with their own texture layers. */
public final class EclipseArmorItem extends ArmorItem {
    public final String family;
    public EclipseArmorItem(String family, Type part) {
        super(ArmorMaterials.NETHERITE, part, new Properties().fireResistant().rarity(Rarity.RARE));
        this.family = family;
    }
    @Override public String getArmorTexture(ItemStack stack, Entity entity, EquipmentSlot slot, String type) {
        int layer = slot == EquipmentSlot.LEGS ? 2 : 1;
        return EclipseMod.MODID + ":textures/models/armor/" + family + "_layer_" + layer + ".png";
    }
}
