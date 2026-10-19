package com.mceclipse.eclipse;

import java.util.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.*;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.eventbus.api.EventPriority;

/** Personal guaranteed boss case for every nearby player who actually fought the boss. */
public final class BossCases {
    private static final String HITS="EclipseCaseContributors";
    private static final int RECENT_TICKS=20*180;
    private static final double MAX_DISTANCE_SQUARED=64*64;
    private static final TagKey<EntityType<?>> BOSSES=TagKey.create(Registries.ENTITY_TYPE,new ResourceLocation(EclipseMod.ID,"case_bosses"));

    @SubscribeEvent(priority=EventPriority.LOWEST)
    public void damage(LivingDamageEvent e){
        LivingEntity mob=e.getEntity();
        if(e.isCanceled()||mob.level().isClientSide||!mob.getType().is(BOSSES))return;
        if(e.getAmount()<=0 || !(e.getSource().getEntity() instanceof ServerPlayer player))return;
        ListTag hits=mob.getPersistentData().getList(HITS,Tag.TAG_COMPOUND);
        for(int i=hits.size()-1;i>=0;i--){
            CompoundTag old=hits.getCompound(i);
            if(!old.hasUUID("player") || old.getUUID("player").equals(player.getUUID())
                || mob.level().getGameTime()-old.getLong("tick")>RECENT_TICKS)hits.remove(i);
        }
        CompoundTag hit=new CompoundTag();
        hit.putUUID("player",player.getUUID());
        hit.putLong("tick",mob.level().getGameTime());
        hits.add(hit);mob.getPersistentData().put(HITS,hits);
    }

    @SubscribeEvent(priority=EventPriority.LOWEST)
    public void death(LivingDeathEvent e){
        LivingEntity mob=e.getEntity();
        if(e.isCanceled()||!(mob.level() instanceof ServerLevel level)||!mob.getType().is(BOSSES))return;
        if(mob.getPersistentData().getBoolean("EclipseCasePaid"))return;
        mob.getPersistentData().putBoolean("EclipseCasePaid",true);
        Set<UUID> paid=new HashSet<>();
        ListTag hits=mob.getPersistentData().getList(HITS,Tag.TAG_COMPOUND);
        for(int i=0;i<hits.size();i++){
            CompoundTag hit=hits.getCompound(i);
            if(!hit.hasUUID("player")||level.getGameTime()-hit.getLong("tick")>RECENT_TICKS)continue;
            UUID playerId=hit.getUUID("player");
            if(!paid.add(playerId))continue;
            ServerPlayer player=level.getServer().getPlayerList().getPlayer(playerId);
            if(player==null||player.level()!=level||player.distanceToSqr(mob)>MAX_DISTANCE_SQUARED)continue;
            String id=mob.getType()==EntityType.ENDER_DRAGON?"eclipse_case":"royal_case";
            ItemStack reward=new ItemStack(EclipseMod.CASES.get(id).get());
            player.getInventory().add(reward);
            if(!reward.isEmpty())player.drop(reward,false);
        }
    }
}
