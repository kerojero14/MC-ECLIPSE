package com.mceclipse.eclipse;

import java.util.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.event.entity.living.LivingDropsEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.*;
import net.minecraftforge.network.NetworkHooks;

@Mod(EclipseMod.ID)
public final class EclipseMod {
    public static final String ID = "eclipse";
    public static final DeferredRegister<Block> BLOCKS = DeferredRegister.create(ForgeRegistries.BLOCKS, ID);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, ID);
    public static final Map<String, RegistryObject<Block>> ORES = new LinkedHashMap<>();
    public static final Map<String, RegistryObject<Item>> RAW = new LinkedHashMap<>();
    public static final Map<String, RegistryObject<Item>> CASES = new LinkedHashMap<>();
    public static final Map<String, RegistryObject<Item>> GEAR = new LinkedHashMap<>();

    // name / host variants / rarity: 0 common, 1 uncommon, 2 rare, 3 epic, 4 legendary, 5 mythic.
    public static final String[] ORE_SPEC = {
        "dusk_ore:sd:0","root_copper:s:0","ash_salt:sd:0",
        "moon_slate:sd:0","star_sandstone:s:0","pale_quartz:sd:0",
        "mist_quartz:s:1","deep_bronze:sd:1","night_opal:sd:1",
        "sun_amber:s:1","blood_jasper:sd:1",
        "aetherite:sd:2","gravium:sd:2","pyroclast:n:2",
        "tide_pearl:sd:2","dream_spar:sd:2",
        "shadowsteel:sd:3","aurora_silver:s:3","soul_crystal:n:3",
        "time_spar:sd:3","skyglass:e:3",
        "kinglight:x:4","void_heart:x:4","prime_blood:x:4",
        "starfall_ore:x:4","eclipsium:x:5","firstlight:x:5",
        "frost_iron:sd:0","ember_shale:sd:0","glow_mica:sd:0",
        "thorn_malachite:sd:1","thunder_spar:s:1","hollow_amber:sd:1",
        "frost_vein:sd:1","echo_crystal:sd:2","stormite:sd:2",
        "umbral_salt:n:2","reef_silver:sd:2","astral_cobalt:e:3",
        "oathstone:sd:3","rift_onyx:n:3","dawnheart:x:4"
    };

    public static final String[] CASE_NAMES = {"weathered_case","arcane_case","abyss_case","royal_case","eclipse_case"};
    public static final int[] COLORS = {0x8C977F,0x4BA6E8,0x9C65DD,0xE9B34F,0xEA617F};

    static {
        for(String entry:ORE_SPEC) {
            String[] s=entry.split(":");
            String name=s[0], variant=s[1];
            int tier=Integer.parseInt(s[2]);
            String rawName=name+(tier>=4 && !name.equals("starfall_ore")?"_shard":"_raw");
            RAW.put(name, ITEMS.register(rawName, () -> new Item(new Item.Properties())));
            if(variant.equals("sd")) { addOre(name,tier);addOre(name+"_deepslate",tier); }
            else addOre(name,tier);
        }
        for(int i=0;i<CASE_NAMES.length;i++) {
            final int caseId=i;
            CASES.put(CASE_NAMES[i],ITEMS.register(CASE_NAMES[i], () -> new CaseItem(caseId, new Item.Properties().stacksTo(16).rarity(Rarity.RARE))));
        }
        GEAR.put("dusk_saber",ITEMS.register("dusk_saber", () -> new SwordItem(Tiers.IRON,3,-2.4f,new Item.Properties())));
        GEAR.put("rootbreaker_axe",ITEMS.register("rootbreaker_axe", () -> new AxeItem(Tiers.IRON,5,-3.0f,new Item.Properties())));
        GEAR.put("mist_bow",ITEMS.register("mist_bow", () -> new BowItem(new Item.Properties().durability(500))));
        GEAR.put("aetherite_pickaxe",ITEMS.register("aetherite_pickaxe", () -> new PickaxeItem(Tiers.DIAMOND,2,-2.7f,new Item.Properties())));
        GEAR.put("shadowsteel_blade",ITEMS.register("shadowsteel_blade", () -> new SwordItem(Tiers.NETHERITE,4,-2.6f,new Item.Properties().fireResistant())));
        GEAR.put("aurora_plate",ITEMS.register("aurora_plate", () -> new ArmorItem(ArmorMaterials.DIAMOND,ArmorItem.Type.CHESTPLATE,new Item.Properties())));
        GEAR.put("void_reaper",ITEMS.register("void_reaper", () -> new SwordItem(Tiers.NETHERITE,5,-3.0f,new Item.Properties().fireResistant())));
        GEAR.put("starfall_bow",ITEMS.register("starfall_bow", () -> new BowItem(new Item.Properties().durability(800))));
        GEAR.put("kinglight_blade",ITEMS.register("kinglight_blade", () -> new SwordItem(Tiers.NETHERITE,5,-2.4f,new Item.Properties().fireResistant())));
        GEAR.put("sunbound_helm",ITEMS.register("sunbound_helm", () -> new ArmorItem(ArmorMaterials.NETHERITE,ArmorItem.Type.HELMET,new Item.Properties().fireResistant())));
        GEAR.put("eclipsium_greatsword",ITEMS.register("eclipsium_greatsword", () -> new SwordItem(Tiers.NETHERITE,7,-3.2f,new Item.Properties().fireResistant())));
        GEAR.put("firstlight_crown",ITEMS.register("firstlight_crown", () -> new ArmorItem(ArmorMaterials.NETHERITE,ArmorItem.Type.HELMET,new Item.Properties().fireResistant())));
    }
    private static void addOre(String name,int tier) {
        RegistryObject<Block> block=BLOCKS.register(name, () -> new DropExperienceBlock(
            BlockBehaviour.Properties.of().strength(2.9f+tier*.55f,6.5f+tier*1.2f).requiresCorrectToolForDrops().sound(SoundType.STONE),
            UniformInt.of(1+tier,3+tier*2)));
        ORES.put(name,block);
        ITEMS.register(name, () -> new BlockItem(block.get(),new Item.Properties()));
    }
    public EclipseMod() {
        IEventBus bus=FMLJavaModLoadingContext.get().getModEventBus();
        BLOCKS.register(bus);ITEMS.register(bus);CaseMenus.MENUS.register(bus);CaseSounds.SOUNDS.register(bus);CaseDungeonLoot.SERIALIZERS.register(bus);
        bus.addListener(this::tabContents);
        MinecraftForge.EVENT_BUS.register(new MobCases());
        MinecraftForge.EVENT_BUS.register(new BossCases());
    }
    private void tabContents(BuildCreativeModeTabContentsEvent e) {
        if(e.getTabKey()==CreativeModeTabs.NATURAL_BLOCKS) ORES.values().forEach(v->e.accept(v.get()));
        if(e.getTabKey()==CreativeModeTabs.INGREDIENTS) RAW.values().forEach(v->e.accept(v.get()));
        if(e.getTabKey()==CreativeModeTabs.COMBAT) {CASES.values().forEach(v->e.accept(v.get()));GEAR.values().forEach(v->e.accept(v.get()));}
    }
    public static ItemStack prize(int caseType,net.minecraft.util.RandomSource random) {
        String[][] loot={
            {"dusk_saber","rootbreaker_axe","mist_bow","aetherite_pickaxe"},
            {"mist_bow","aetherite_pickaxe","shadowsteel_blade","aurora_plate","void_reaper"},
            {"shadowsteel_blade","aurora_plate","void_reaper","starfall_bow","kinglight_blade","eclipsium_greatsword"},
            {"kinglight_blade","starfall_bow","sunbound_helm","void_reaper","firstlight_crown","eclipsium_greatsword"},
            {"eclipsium_greatsword","firstlight_crown","void_reaper","kinglight_blade","aurora_plate","starfall_bow"}
        };
        int[][] weights={
            {40,32,23,5},{30,30,22,13,5},{25,20,22,18,14,1},
            {25,24,20,15,11,5},{28,22,18,12,10,10}
        };
        int tier=Math.max(0,Math.min(4,caseType));int roll=random.nextInt(100);
        String chosen=loot[tier][0];
        for(int i=0;i<weights[tier].length;i++){roll-=weights[tier][i];if(roll<0){chosen=loot[tier][i];break;}}
        return new ItemStack(GEAR.get(chosen).get());
    }
    public static final class CaseItem extends Item {
        final int variant;
        public CaseItem(int variant,Properties properties){super(properties);this.variant=variant;}
        @Override public InteractionResultHolder<ItemStack> use(Level level,Player user,InteractionHand hand){
            ItemStack stack=user.getItemInHand(hand);
            if(!level.isClientSide && user instanceof ServerPlayer player){
                ItemStack reward=prize(variant,level.random);
                if(!player.getAbilities().instabuild)stack.shrink(1);
                ItemStack remaining=reward.copy();
                player.getInventory().add(remaining);
                if(!remaining.isEmpty())player.drop(remaining,false);
                NetworkHooks.openScreen(player,new CaseMenu.Provider(variant,reward),buffer->{buffer.writeVarInt(variant);buffer.writeItem(reward);});
            }
            return InteractionResultHolder.sidedSuccess(stack,level.isClientSide);
        }
    }
    public static final class MobCases {
        private static final TagKey<EntityType<?>> BOSSES=TagKey.create(Registries.ENTITY_TYPE,new ResourceLocation(ID,"case_bosses"));
        private static final TagKey<EntityType<?>> MINIBOSSES=TagKey.create(Registries.ENTITY_TYPE,new ResourceLocation(ID,"case_minibosses"));
        @SubscribeEvent public void mobDrop(LivingDropsEvent event) {
            LivingEntity mob=event.getEntity();
            if(!(mob.level() instanceof ServerLevel level))return;
            EntityType<?> type=mob.getType();
            if(!(event.getSource().getEntity() instanceof ServerPlayer))return;
            double chance;int caseIndex;
            if(type.is(BOSSES))return;
            if(type.is(MINIBOSSES)){chance=.35;caseIndex=2;}
            else if(mob instanceof EnderMan || mob instanceof Witch){chance=.0015;caseIndex=0;}
            else if(mob instanceof Zombie || mob instanceof Skeleton || mob instanceof Spider || mob instanceof Creeper){chance=.0005;caseIndex=0;}
            else return;
            if(level.random.nextDouble()<chance)
                event.getDrops().add(new ItemEntity(level,mob.getX(),mob.getY(),mob.getZ(),new ItemStack(CASES.get(CASE_NAMES[caseIndex]).get())));
        }
    }
}
