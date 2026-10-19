package com.mceclipse.eclipse;

import java.util.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.util.RandomSource;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.event.entity.living.LivingDropsEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.*;
import net.minecraftforge.network.NetworkHooks;

@Mod(EclipseMod.ID)
public final class EclipseMod {
    public static final String ID="eclipse_ores";
    public static final DeferredRegister<Block> BLOCKS=DeferredRegister.create(ForgeRegistries.BLOCKS,ID);
    public static final DeferredRegister<Item> ITEMS=DeferredRegister.create(ForgeRegistries.ITEMS,ID);
    public static final DeferredRegister<CreativeModeTab> TABS=DeferredRegister.create(Registries.CREATIVE_MODE_TAB,ID);
    public static final List<OreTypes.Family> FAMILIES=new ArrayList<>();
    public static final Map<String,OreTypes.Family> FAMILY_BY_NAME=new LinkedHashMap<>();
    public static final Map<String,RegistryObject<Block>> ORES=new LinkedHashMap<>();
    public static final Map<String,RegistryObject<Item>> RAW=new LinkedHashMap<>();
    public static final Map<String,RegistryObject<Item>> INGOTS=new LinkedHashMap<>();
    public static final Map<String,RegistryObject<Item>> REFINED=new LinkedHashMap<>();
    public static final Map<String,RegistryObject<Item>> CASES=new LinkedHashMap<>();
    public static final Map<String,RegistryObject<Item>> GEAR=new LinkedHashMap<>();
    public static final String[] ORE_SPEC={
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
    public static final String[] CASE_NAMES={"weathered_case","arcane_case","abyss_case","royal_case","eclipse_case"};
    public static final int[] COLORS={0x8C977F,0x4BA6E8,0x9C65DD,0xE9B34F,0xEA617F};

    public static final RegistryObject<CreativeModeTab> CREATIVE_TAB=TABS.register("ores_and_cases",()->
        CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.eclipse_ores"))
            .icon(()->new ItemStack(CASES.get("arcane_case").get()))
            .displayItems((params,output)->{
                for(OreTypes.Family f:FAMILIES) {
                    output.accept(f.block.get());
                    if(f.deepslate!=null)output.accept(f.deepslate.get());
                }
                for(OreTypes.Family f:FAMILIES) {
                    output.accept(f.raw.get());
                    output.accept(f.ingot.get());
                    if(f.refined!=null)output.accept(f.refined.get());
                }
                for(OreTypes.Kind kind:OreTypes.Kind.values())
                    for(OreTypes.Family f:FAMILIES)output.accept(f.gear.get(kind).get());
                for(String name:CASE_NAMES)output.accept(CASES.get(name).get());
            }).build());

    static {
        int index=0;
        for(String entry:ORE_SPEC) {
            String[] parts=entry.split(":");
            if(parts.length!=3)throw new IllegalArgumentException(entry);
            int rank=Integer.parseInt(parts[2]);
            OreTypes.Family f=new OreTypes.Family(parts[0],parts[1],rank,index++);
            if(FAMILY_BY_NAME.putIfAbsent(f.name,f)!=null)
                throw new IllegalStateException("Duplicate family "+f.name);
            FAMILIES.add(f);
            f.raw=ITEMS.register(f.name+"_raw",()->new Item(OreTypes.itemProps(f)));
            f.ingot=ITEMS.register(f.name+"_ingot",()->new Item(OreTypes.itemProps(f)));
            RAW.put(f.name,f.raw);
            INGOTS.put(f.name,f.ingot);
            if(f.rank>=3) {
                f.refined=ITEMS.register("refined_"+f.name+"_ingot",()->new Item(OreTypes.itemProps(f)));
                REFINED.put(f.name,f.refined);
            }
            f.block=registerOre(f,f.name);
            if(f.host.equals("sd"))f.deepslate=registerOre(f,f.name+"_deepslate");
            for(OreTypes.Kind kind:OreTypes.Kind.values()) {
                String key=f.name+"_"+kind.suffix;
                RegistryObject<Item> item=ITEMS.register(key,()->OreTypes.makeGear(f,kind));
                f.gear.put(kind,item);
                if(GEAR.putIfAbsent(key,item)!=null)
                    throw new IllegalStateException("Duplicate equipment "+key);
            }
        }
        for(int i=0;i<CASE_NAMES.length;i++) {
            final int variant=i;
            String name=CASE_NAMES[i];
            CASES.put(name,ITEMS.register(name,()->
                new CaseItem(variant,new Item.Properties().stacksTo(16).rarity(Rarity.RARE))));
        }
        if(FAMILIES.size()!=42||GEAR.size()!=420||ORES.size()!=65||CASES.size()!=5)
            throw new IllegalStateException("Incomplete ECLIPSE item/block registrations");
    }

    private static RegistryObject<Block> registerOre(OreTypes.Family f,String id){
        float hardness=2.6f+f.rank*.75f+f.index%3*.12f;
        RegistryObject<Block> block=BLOCKS.register(id,()->new DropExperienceBlock(
            BlockBehaviour.Properties.of()
                .strength(hardness,6.5f+f.rank*1.5f)
                .requiresCorrectToolForDrops()
                .sound(SoundType.STONE),
            UniformInt.of(1+f.rank,2+f.rank*2)));
        ORES.put(id,block);
        ITEMS.register(id,()->new BlockItem(block.get(),new Item.Properties()));
        return block;
    }

    public EclipseMod(){
        IEventBus bus=FMLJavaModLoadingContext.get().getModEventBus();
        BLOCKS.register(bus);
        ITEMS.register(bus);
        TABS.register(bus);
        CaseMenus.MENUS.register(bus);
        CaseSounds.SOUNDS.register(bus);
        CaseDungeonLoot.SERIALIZERS.register(bus);
        bus.addListener(this::tabContents);
        MinecraftForge.EVENT_BUS.register(new MobCases());
        MinecraftForge.EVENT_BUS.register(new BossCases());
        MinecraftForge.EVENT_BUS.register(new OreAbilities());
        MinecraftForge.EVENT_BUS.register(new OreAudit());
    }

    private void tabContents(BuildCreativeModeTabContentsEvent event) {
        if(event.getTabKey()!=CreativeModeTabs.SEARCH)return;
        for(OreTypes.Family f:FAMILIES) {
            event.accept(f.block.get());
            if(f.deepslate!=null)event.accept(f.deepslate.get());
            event.accept(f.raw.get());
            event.accept(f.ingot.get());
            if(f.refined!=null)event.accept(f.refined.get());
            for(OreTypes.Kind kind:OreTypes.Kind.values())event.accept(f.gear.get(kind).get());
        }
        for(String name:CASE_NAMES)event.accept(CASES.get(name).get());
    }

    /** Deterministic rarity weights; all rewards exist in the item registry. */
    public static ItemStack prize(int type,RandomSource rng){
        int caseType=Math.max(0,Math.min(4,type));
        final int[][] weights={
            {65,28,6,1,0,0},
            {0,58,31,10,1,0},
            {0,0,50,37,12,1},
            {0,0,0,48,43,9},
            {0,0,0,0,63,37}
        };
        int roll=rng.nextInt(100);
        int rank=-1;
        for(int i=0;i<6;i++)if((roll-=weights[caseType][i])<0){rank=i;break;}
        if(rank<0)throw new IllegalStateException("Mystery Case weights invalid");
        List<OreTypes.Family> eligible=new ArrayList<>();
        for(OreTypes.Family f:FAMILIES)if(f.rank==rank)eligible.add(f);
        if(eligible.isEmpty())throw new IllegalStateException("No registered reward for rank "+rank);
        OreTypes.Family f=eligible.get(rng.nextInt(eligible.size()));
        OreTypes.Kind[] types=OreTypes.Kind.values();
        return f.equipmentStack(types[rng.nextInt(types.length)]);
    }

    public static final class CaseItem extends Item {
        private final int type;
        public CaseItem(int type,Properties properties){super(properties);this.type=type;}
        @Override public InteractionResultHolder<ItemStack> use(Level level,Player player,InteractionHand hand) {
            ItemStack stack=player.getItemInHand(hand);
            if(!level.isClientSide&&player instanceof ServerPlayer user) {
                ItemStack reward=prize(type,level.random);
                // Award on server exactly once per consumed case, before the visual-only reel.
                if(!user.getAbilities().instabuild)stack.shrink(1);
                ItemStack remaining=reward.copy();
                user.getInventory().add(remaining);
                if(!remaining.isEmpty())user.drop(remaining,false);
                NetworkHooks.openScreen(user,new CaseMenu.Provider(type,reward),
                    data->{data.writeVarInt(type);data.writeItem(reward);});
                user.getCooldowns().addCooldown(this,10);
            }
            return InteractionResultHolder.sidedSuccess(stack,level.isClientSide);
        }
    }

    public static final class MobCases {
        private static final TagKey<EntityType<?>> BOSSES=TagKey.create(Registries.ENTITY_TYPE,new ResourceLocation(ID,"case_bosses"));
        private static final TagKey<EntityType<?>> MINI=TagKey.create(Registries.ENTITY_TYPE,new ResourceLocation(ID,"case_minibosses"));
        private static final TagKey<EntityType<?>> ELITE=TagKey.create(Registries.ENTITY_TYPE,new ResourceLocation(ID,"case_elites"));
        @SubscribeEvent
        public void loot(LivingDropsEvent event) {
            LivingEntity mob=event.getEntity();
            if(!(mob.level() instanceof ServerLevel level))return;
            if(!(event.getSource().getEntity() instanceof ServerPlayer))return;
            EntityType<?> entity=mob.getType();
            if(entity.is(BOSSES))return; // guaranteed individual rewards handled by BossCases
            int caseType;
            double chance;
            if(entity.is(MINI)){caseType=2;chance=.35;}
            else if(entity.is(ELITE)){caseType=1;chance=.02;}
            else if(mob instanceof EnderMan||mob instanceof Witch){caseType=0;chance=.0015;}
            else if(mob instanceof Zombie||mob instanceof Skeleton||mob instanceof Spider||mob instanceof Creeper){caseType=0;chance=.0005;}
            else return;
            if(level.random.nextDouble()<chance)
                event.getDrops().add(new ItemEntity(level,mob.getX(),mob.getY(),mob.getZ(),
                    new ItemStack(CASES.get(CASE_NAMES[caseType]).get())));
        }
    }
}
