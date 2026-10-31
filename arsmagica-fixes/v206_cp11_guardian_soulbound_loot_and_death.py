#!/usr/bin/env python3
"""CP11 v2.06 – actual Soulbound Guardian rewards on player death.

Original Mithion ItemsCommonProxy constructs all rare Guardian rewards
with AMEnchantmentHelper.soulbindStack(...). CP9 rare loot dropped plain
unmarked stacks. A real Forge-compatible death-protection mechanism is
needed, not merely visual glint. This patch marks nine real rare loot
entries with cp11Soulbound NBT and retains ONLY those nine real registered
items on a player's death. Saved in player persistent data until respawn,
then restored exactly once. Inventory-full items are physically dropped.
Original enchant item class visuals and generic Soulbound enchant of all
non-Guardian items remain a separate CP14 parity concern.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v206_cp11_guardian_soulbound_loot_and_death.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
rare={
 "arcane":"arcane_guardian_spellbook",
 "earth":"earth_armor","ender":"ender_boots","fire":"fire_ears",
 "ice":"winter_arm","life":"life_ward",
 "lightning":"lightning_charm","nature":"nature_scythe",
 "water":"water_orbs"
}
tables=root/"src/main/generated/data/arsmagicalegacy/loot_tables/entities"
for guardian,item in rare.items():
 p=tables/(guardian+"_guardian.json")
 d=json.loads(p.read_text(encoding="utf-8"))
 if len(d.get("pools",[]))!=3:raise RuntimeError("CP11 rare reward pool drift "+guardian)
 entry=d["pools"][2]["entries"][0]
 if entry["name"]!="arsmagicalegacy:"+item:
    raise RuntimeError("CP11 mismatch rare Guardian reward "+guardian)
 functions=entry.setdefault("functions",[])
 if functions:raise RuntimeError("CP11 rare reward already has custom functions "+guardian)
 functions.append({"function":"minecraft:set_nbt",
     "tag":"{cp11Soulbound:1b}"})
 p.write_text(json.dumps(d,indent=2)+"\n",encoding="utf-8")

p=src/"common/item/EclipseGuardianSoulboundEvents.java"
if p.exists():raise RuntimeError("CP11 Soulbound event class duplicate")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.living.LivingDropsEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.ArrayList;
import java.util.Set;

/** Original boss-relic soulbinding semantics on actual player death.
 * Never auto-retain items unless the real Guardian loot entry explicitly
 * contains cp11Soulbound and its item is one of the nine historical
 * registered reward IDs. Unlike a generic keepInventory toggle, only
 * the tagged relic is kept; all ordinary drops obey modpack rules.
 */
@Mod.EventBusSubscriber(modid=ArsMagicaAPI.MOD_ID,
    bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseGuardianSoulboundEvents {
    private EclipseGuardianSoulboundEvents(){}
    public static final String SOULBOUND="cp11Soulbound";
    private static final String PENDING="cp11SoulboundPending";

    public static boolean isSoulbound(ItemStack stack){
        if(stack.isEmpty()||!stack.hasTag()
            ||!stack.getTag().getBoolean(SOULBOUND))return false;
        Item i=stack.getItem();
        return i==AMItems.ARCANE_GUARDIAN_SPELLBOOK.get()
            ||i==AMItems.EARTH_ARMOR.get()
            ||i==AMItems.ENDER_BOOTS.get()
            ||i==AMItems.FIRE_EARS.get()
            ||i==AMItems.WINTER_ARM.get()
            ||i==AMItems.LIFE_WARD.get()
            ||i==AMItems.LIGHTNING_CHARM.get()
            ||i==AMItems.NATURE_SCYTHE.get()
            ||i==AMItems.WATER_ORBS.get();
    }
    @SubscribeEvent(priority=EventPriority.LOWEST)
    public static void onDrops(LivingDropsEvent event){
        if(!(event.getEntity() instanceof ServerPlayer player))return;
        var data=player.getPersistentData();
        ListTag saved=data.contains(PENDING,Tag.TAG_LIST)
             ?data.getList(PENDING,Tag.TAG_COMPOUND):new ListTag();
        for(ItemEntity entity:new ArrayList<>(event.getDrops())){
            ItemStack stack=entity.getItem();
            if(!isSoulbound(stack))continue;
            saved.add(stack.copy().save(new CompoundTag()));
            event.getDrops().remove(entity);
            entity.discard();
        }
        if(!saved.isEmpty())data.put(PENDING,saved);
    }
    @SubscribeEvent public static void onClone(PlayerEvent.Clone event){
        if(!event.isWasDeath())return;
        CompoundTag original=event.getOriginal().getPersistentData();
        if(original.contains(PENDING,Tag.TAG_LIST))
            event.getEntity().getPersistentData().put(PENDING,
                original.getList(PENDING,Tag.TAG_COMPOUND).copy());
    }
    @SubscribeEvent public static void onRespawn(PlayerEvent.PlayerRespawnEvent event){
        restore(event.getEntity());
    }
    @SubscribeEvent public static void onLogin(PlayerEvent.PlayerLoggedInEvent event){
        restore(event.getEntity());
    }
    private static void restore(Player player){
        if(!(player instanceof ServerPlayer sp))return;
        CompoundTag data=sp.getPersistentData();
        if(!data.contains(PENDING,Tag.TAG_LIST))return;
        ListTag toRestore=data.getList(PENDING,Tag.TAG_COMPOUND);
        // Mark consumed BEFORE inserting to avoid recapture/duplication if
        // a mod handles player inventory changes synchronously.
        data.remove(PENDING);
        for(int i=0;i<toRestore.size();i++){
            ItemStack stack=ItemStack.of(toRestore.getCompound(i));
            if(!isSoulbound(stack))continue;
            ItemStack remainder=stack.copy();
            sp.getInventory().add(remainder);
            if(!remainder.isEmpty())sp.drop(remainder,false);
        }
        sp.inventoryMenu.broadcastChanges();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.205")!=1:raise RuntimeError("CP11 v2.06 requires v2.05")
props.write_text(s.replace("mod_version=1.5.0-restored.205",
                        "mod_version=1.5.0-restored.206"),encoding="utf-8")
print("CP11 v2.06 nine historical rare loot stacks marked Soulbound with genuine player-death retention; no run.")
