#!/usr/bin/env python3
"""CP11 v2.14 – original passive mana armor repair + XP formula.

Original ArmorHelper.HandleArmorInfusion:
 - damage-only equipped AM armor costs a small mana fraction per tick
 - partial repairs bank per armor slot until >1, then repair integer
 - four matching AM material pieces reduce total cost by 25%
Original ArmorEventHandler.doXPInfusion:
 - on taking damage (xpMin=.01,xpMax=clamp(.05..5)): rand*.01+xpMax-.01
 - on kills (xpMin=1,xpMax=min(20,maxHealth)): rand*1+xpMax-1
 - armor-XP multiplier from server configuration
This patch replaces the inaccurate MageArmorItem.inventoryTick which
auto-repaired ANY damaged MageArmorItem in inventory every tick for 5–10
mana per durability. Event-driven equipped-only server repairs now use
the original fractional costs. A configurable armor XP factor is added.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v214_cp11_historical_mana_armor_repair.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace(rel,old,new,label):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:
    raise RuntimeError("CP11 v2.14 source drift "+label+" count="+str(s.count(old)))
 p.write_text(s.replace(old,new,1),encoding="utf-8")

replace("Config.java",
"""        public final ForgeConfigSpec.BooleanValue CP11_FIREPROT_CHANGES_LAVA;""",
"""        public final ForgeConfigSpec.BooleanValue CP11_FIREPROT_CHANGES_LAVA;
        public final ForgeConfigSpec.DoubleValue CP11_ARMOR_XP_FACTOR;""",
"XP configuration field")
replace("Config.java",
"""            builder.pop();
            ENABLE_INSCRIPTION_TABLE_IN_WORLD_UPGRADING = builder""",
"""            CP11_ARMOR_XP_FACTOR = builder
                    .comment("Multiplies Armor Imbuement XP from taking damage and killing mobs. Historical config ArmorXPInfusionFactor, default assumed 1.0.")
                    .defineInRange("armor_xp_factor",1.0d,0d,100d);
            builder.pop();
            ENABLE_INSCRIPTION_TABLE_IN_WORLD_UPGRADING = builder""",
"XP config default")
replace("common/item/MageArmorItem.java",
"""    @Override
    public void inventoryTick(ItemStack pStack, Level pLevel, Entity pEntity, int pSlotId, boolean pIsSelected) {
        if (pEntity instanceof LivingEntity living && pStack.isDamaged()) {
            var helper = ArsMagicaAPI.get().getManaHelper();
            if (helper.getMana(living) > mana) {
                pStack.setDamageValue(pStack.getDamageValue() - 1);
                helper.decreaseMana(living, mana);
            }
        }
        super.inventoryTick(pStack, pLevel, pEntity, pSlotId, pIsSelected);
    }""",
"""    // Passive self-repair is now handled by EclipseManaArmorRepairEvents:
    // equipped armor ONLY, historical fractional bank and mana cost,
    // 25% discount for a matching full four-piece set. Inventories
    // must never repair spare armor for free in the background.""",
"eliminate broken inventory-wide auto repair")
p=src/"common/block/imbuer/EclipseManaArmorRepairEvents.java"
if p.exists():raise RuntimeError("CP11 passive armor repair class already exists")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.MageArmorItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseGuardianArmorItem;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.ArrayList;
import java.util.List;

/** Historical ArmorHelper.HandleArmorInfusion() resource economy.
 * Always computed server-side, no inventory-wide MageArmor auto-repair.
 * Partial repair bank follows the actual ItemStack via NBT, preventing
 * duplicating a bank when players swap items or dimension.
 */
@Mod.EventBusSubscriber(modid=ArsMagicaAPI.MOD_ID,
    bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseManaArmorRepairEvents {
    private EclipseManaArmorRepairEvents(){}
    private static final String BANK="cp11ManaRepairBank";
    private static final EquipmentSlot[] SLOTS={
        EquipmentSlot.HEAD,EquipmentSlot.CHEST,
        EquipmentSlot.LEGS,EquipmentSlot.FEET
    };
    private record Material(String group,double manaCost,double repairRate){}
    private static Material material(ItemStack stack){
        if(stack.isEmpty())return null;
        if(stack.getItem() instanceof EclipseGuardianArmorItem)
            return new Material("unique",.31034125d,.2464095d);
        if(stack.getItem() instanceof MageArmorItem mage){
            return switch(mage.getMaterial().getName()){
                case "mage"->new Material("mage",.055588625d,.06670635d);
                case "battlemage"->new Material("battlemage",.31034125d,.2464095d);
                case "archmage"->new Material("archmage",.44065625d,.3751875d);
                default->null;
            };
        }
        return null;
    }
    public static double repairBank(ItemStack stack){
        CompoundTag root=stack.getTagElement("AMArmorProperties");
        return root==null?0:root.getDouble(BANK);
    }
    @SubscribeEvent public static void serverRepair(TickEvent.PlayerTickEvent e){
        if(e.phase!=TickEvent.Phase.END
           ||e.player.level().isClientSide()
           ||e.player.isSpectator()||e.player.isDeadOrDying())return;
        Player player=e.player;
        int equipped=0;String fullSetGroup=null;boolean sameMaterial=true;
        List<ItemStack> damaged=new ArrayList<>();
        List<Material> repairing=new ArrayList<>();
        double cost=0;
        for(EquipmentSlot slot:SLOTS){
            ItemStack stack=player.getItemBySlot(slot);
            Material type=material(stack);
            if(type==null){sameMaterial=false;continue;}
            equipped++;
            if(fullSetGroup==null)fullSetGroup=type.group();
            else if(!fullSetGroup.equals(type.group()))sameMaterial=false;
            if(!stack.isDamaged())continue;
            damaged.add(stack);repairing.add(type);
            cost+=type.manaCost();
        }
        if(damaged.isEmpty() ||cost<=0)return;
        boolean fullSet=equipped==4&&sameMaterial;
        if(fullSet)cost*=.75d;
        var mana=ArsMagicaAPI.get().getManaHelper();
        float current=mana.getMana(player);
        if(!Float.isFinite(current)||current<=cost)return;
        // Deduct one shared cost so broken mixed sets cannot double
        // spend or avoid the original 25-percent matching-set bonus.
        mana.decreaseMana(player,(float)cost);
        for(int i=0;i<damaged.size();i++){
            ItemStack stack=damaged.get(i);
            Material type=repairing.get(i);
            CompoundTag tag=stack.getOrCreateTagElement("AMArmorProperties");
            double bank=tag.getDouble(BANK);
            if(!Double.isFinite(bank)||bank<0d)bank=0d;
            bank+=type.repairRate();
            int repair=(int)Math.floor(bank);
            if(repair>0){
                stack.setDamageValue(Math.max(0,stack.getDamageValue()-repair));
                bank-=repair;
            }
            tag.putDouble(BANK,bank);
        }
    }
}
""",encoding="utf-8")
p=src/"common/block/imbuer/EclipseArmorExperienceEvents.java"
s=p.read_text(encoding="utf-8")
old="""        addArmorXp(player,Math.max(.01d,bounded*.15d));"""
new="""        // Exact historical ArmorEventHandler randomXP expression:
        // rand*xpMin + (xpMax-xpMin), config multiplier applied once.
        double amount=(bounded-.01d+player.getRandom().nextDouble()*.01d)
            *com.github.minecraftschurlimods.arsmagicalegacy.Config.SERVER.CP11_ARMOR_XP_FACTOR.get();
        addArmorXp(player,Math.max(0d,amount));"""
if s.count(old)!=1:raise RuntimeError("CP11 v2.14 damage XP old anchor moved")
s=s.replace(old,new,1)
old="""        addArmorXp(player,Math.max(1d,Math.min(20d,slain.getMaxHealth())));"""
new="""        double hp=Math.max(1d,Math.min(20d,slain.getMaxHealth()));
        double amount=(hp-1d+player.getRandom().nextDouble())
            *com.github.minecraftschurlimods.arsmagicalegacy.Config.SERVER.CP11_ARMOR_XP_FACTOR.get();
        addArmorXp(player,Math.max(0d,amount));"""
if s.count(old)!=1:raise RuntimeError("CP11 v2.14 kill XP old anchor moved")
p.write_text(s.replace(old,new,1),encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.213")!=1:raise RuntimeError("CP11 v2.14 requires v2.13")
props.write_text(s.replace("mod_version=1.5.0-restored.213","mod_version=1.5.0-restored.214"),encoding="utf-8")
print("CP11 v2.14 original mana/repair fractional bank and 25% fullset discount + equipped only + historical configurable armor XP factor; no Java build")
