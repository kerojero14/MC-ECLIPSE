package com.mceclipse.eclipse;

import java.util.Locale;
import java.util.Set;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.registries.ForgeRegistries;

/** Actual server-side weapons, armor and mining affinity effects. */
final class OreAbilities {
    private static final TagKey<Block> ORE_TAG=TagKey.create(Registries.BLOCK,new ResourceLocation("forge","ores"));
    private static final Set<String> FIRE=Set.of("pyroclast","sun_amber","ember_shale","eclipsium","dawnheart");
    private static final Set<String> FROST=Set.of("frost_iron","frost_vein","moon_slate","mist_quartz","skyglass");
    private static final Set<String> STORM=Set.of("thunder_spar","stormite","starfall_ore","astral_cobalt","gravium");
    private static final Set<String> VAMPIRIC=Set.of("blood_jasper","shadowsteel","void_heart","prime_blood","night_opal");
    private static final Set<String> CURSE=Set.of("dream_spar","umbral_salt","time_spar","rift_onyx","soul_crystal");
    private static final Set<String> MAGIC=Set.of("aetherite","aurora_silver","firstlight","kinglight","oathstone","hollow_amber");

    @SubscribeEvent(priority=EventPriority.LOWEST)
    public void combat(LivingHurtEvent event) {
        if(event.isCanceled()||!(event.getEntity().level() instanceof ServerLevel level))return;
        LivingEntity victim=event.getEntity();
        if(event.getSource().getEntity() instanceof Player attacker) {
            Item wielded=attacker.getMainHandItem().getItem();
            if(wielded instanceof OreTypes.OreEquipment equipment
                && equipment.family().rank>=2
                && (equipment.kind()==OreTypes.Kind.SWORD
                    || equipment.kind()==OreTypes.Kind.AXE
                    || equipment.kind()==OreTypes.Kind.HAMMER)) {
                OreTypes.Family family=equipment.family();
                float probability=Math.min(.32f,.08f+.032f*family.rank);
                if(level.random.nextFloat()<probability) {
                    String id=family.name;
                    if(FIRE.contains(id)) {
                        victim.setSecondsOnFire(3+family.rank);
                        event.setAmount(event.getAmount()+.7f+.3f*family.rank);
                    } else if(FROST.contains(id)) {
                        victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,75+family.rank*16,
                            family.rank>=4?1:0));
                    } else if(STORM.contains(id)) {
                        // Vanilla lightning damage source is real damage; it is not an infinite event loop
                        // because it has no player attacker.
                        victim.hurt(level.damageSources().lightningBolt(),1f+family.rank*.5f);
                    } else if(VAMPIRIC.contains(id)) {
                        attacker.heal(Math.min(2.5f,event.getAmount()*.15f));
                    } else if(CURSE.contains(id)) {
                        victim.addEffect(new MobEffectInstance(MobEffects.WEAKNESS,95+family.rank*15,0));
                    } else if(MAGIC.contains(id)) {
                        attacker.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE,65+family.rank*10,0));
                    } else {
                        // Every other rare family has a gameplay effect too.
                        switch(family.index%3) {
                            case 0 -> victim.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,75,0));
                            case 1 -> victim.addEffect(new MobEffectInstance(MobEffects.WEAKNESS,80,0));
                            default -> attacker.heal(Math.min(1.5f,event.getAmount()*.11f));
                        }
                    }
                }
            }
        }
        if(victim instanceof Player player) {
            DamageSource source=event.getSource();
            String type=source.getMsgId().toLowerCase(Locale.ROOT);
            boolean magic=type.contains("magic")||type.contains("wither")||type.contains("sonic")
                ||type.contains("dragon")||type.contains("indirectmagic");
            boolean fire=type.contains("fire")||type.contains("lava")||type.contains("hotfloor");
            if(!magic&&!fire)return;
            float reduction=0;
            for(EquipmentSlot slot:new EquipmentSlot[]{EquipmentSlot.HEAD,EquipmentSlot.CHEST,
                EquipmentSlot.LEGS,EquipmentSlot.FEET}) {
                ItemStack stack=player.getItemBySlot(slot);
                if(!(stack.getItem() instanceof OreTypes.OreEquipment gear))continue;
                if(gear.family().rank<3)continue;
                String id=gear.family().name;
                if(magic&&(MAGIC.contains(id)||gear.family().rank>=5))
                    reduction+=.095f+.008f*gear.family().rank;
                if(fire&&(FIRE.contains(id)||gear.family().rank>=5))
                    reduction+=.085f+.012f*gear.family().rank;
            }
            event.setAmount(event.getAmount()*(1-Math.min(.55f,reduction)));
        }
    }

    @SubscribeEvent(priority=EventPriority.LOWEST)
    public void mining(BlockEvent.BreakEvent event) {
        if(event.isCanceled()||!(event.getLevel() instanceof ServerLevel level))return;
        Player player=event.getPlayer();
        if(player==null||player.getAbilities().instabuild)return;
        Item held=player.getMainHandItem().getItem();
        if(!(held instanceof OreTypes.OreEquipment gear))return;
        if(gear.family().rank<2 || !(gear.kind()==OreTypes.Kind.PICKAXE
                                   || gear.kind()==OreTypes.Kind.HAMMER))return;
        if(!event.getState().is(ORE_TAG))return;
        ResourceLocation oreId=ForgeRegistries.BLOCKS.getKey(event.getState().getBlock());
        if(oreId==null||!EclipseMod.ID.equals(oreId.getNamespace()))return;
        String name=oreId.getPath().replace("_deepslate","");
        OreTypes.Family ore=EclipseMod.FAMILY_BY_NAME.get(name);
        if(ore==null)return;
        float chance=.03f+.025f*gear.family().rank;
        if(level.random.nextFloat()>=chance)return;
        // Bonus output is intentionally independent of Silk Touch / Fortune and
        // never alters vanilla loot-table drops; awarded once on a successful break.
        ItemStack bonus=new ItemStack(ore.raw.get());
        player.getInventory().add(bonus);
        if(!bonus.isEmpty())player.drop(bonus,false);
    }
}
