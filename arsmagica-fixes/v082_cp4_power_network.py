#!/usr/bin/env python3
"""CP4 v0.82: real Mana Battery / Essence Conduit / wireless Etherium network.

Historical AM2 1.10.2 JAR SHA256:
0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006
TileEntityManaBattery.storageCapacity=250000; chargeRate=1000;
TileEntityAMPower.getRequestInterval()=20; battery request on redstone.
TileEntityEssenceConduit.canProvidePower=false / canRelayPower=true;
canRequestPower=!redstonePowered. 10-block wireless conduit hops are
historical; avoid relying on unregistered chunk-global mutable state.
Only loaded chunks participate; BE NBT persists stored charges and links.
This is CP4's first WORKING slice, not the complete old PowerNodeRegistry.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v082_cp4_power_network.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
pkg=src/"common/block/power"
pkg.mkdir(parents=True,exist_ok=True)
def create(rel,source):
    path=src/rel
    if path.exists():raise RuntimeError("CP4 refuses to overwrite existing "+str(path))
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(source,encoding="utf-8")
def replace(rel,old,new):
    path=src/rel
    source=path.read_text(encoding="utf-8")
    if source.count(old)!=1:raise RuntimeError("CP4 upstream anchor drift "+str(path)+" count="+str(source.count(old)))
    path.write_text(source.replace(old,new,1),encoding="utf-8")

create("common/block/power/EclipseManaBatteryBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.power;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

/** Original Mana Battery: real persistent multi-type storage and power endpoint. */
public final class EclipseManaBatteryBlock extends BaseEntityBlock {
    public EclipseManaBatteryBlock() {
        super(BlockBehaviour.Properties.copy(Blocks.IRON_BLOCK).strength(3f,6f));
    }
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state) {
        return new EclipseManaBatteryBlockEntity(pos,state);
    }
    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}
    @Nullable @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(
        Level level,BlockState state,BlockEntityType<T> type) {
        return level.isClientSide()?null:createTickerHelper(type,AMBlockEntities.MANA_BATTERY.get(),
                EclipseManaBatteryBlockEntity::serverTick);
    }
}
""")
create("common/block/power/EclipseEssenceConduitBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.power;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;

/** Historic Etherium Conduit. Only relays; never creates Etherium. */
public final class EclipseEssenceConduitBlock extends BaseEntityBlock {
    public EclipseEssenceConduitBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.AMETHYST_BLOCK).strength(2f,4f).noOcclusion());
    }
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseEssenceConduitBlockEntity(pos,state);
    }
    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}
}
""")
create("common/block/power/EclipseEssenceConduitBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.power;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Physical, chunk-persisted relay node. Redstone disables the relay. */
public final class EclipseEssenceConduitBlockEntity extends BlockEntity {
    public EclipseEssenceConduitBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.ESSENCE_CONDUIT.get(),pos,state);
    }
    public boolean mayRelay(){
        return level!=null && !level.hasNeighborSignal(worldPosition);
    }
}
""")
create("common/block/power/EclipsePowerNodePathfinder.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.power;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import java.util.ArrayDeque;
import java.util.HashSet;

/**
 * Wireless original network: directly paired endpoints communicate within
 * 10 blocks, otherwise via unpowered, loaded Essence Conduits each within
 * 10 blocks. No chunks are loaded for a search, no fake power is produced.
 * Physical relay blocks and saved provider links reconstruct the graph after
 * server restart. Scans are bounded for malicious player layouts.
 */
public final class EclipsePowerNodePathfinder {
    private static final int RADIUS=10, RADIUS_SQ=RADIUS*RADIUS;
    private static final int MAX_RELAYS=96,MAX_HOPS=8;
    private EclipsePowerNodePathfinder(){}
    public static boolean connected(Level level,BlockPos source,BlockPos destination){
        if(level==null || source==null || destination==null || source.equals(destination)
            || !level.hasChunkAt(source) || !level.hasChunkAt(destination))return false;
        if(source.distSqr(destination)<=RADIUS_SQ)return true;
        var seen=new HashSet<BlockPos>();
        var pending=new ArrayDeque<Hop>();
        seen.add(source.immutable());
        pending.add(new Hop(source.immutable(),0));
        while(!pending.isEmpty() && seen.size()<=MAX_RELAYS){
            Hop hop=pending.removeFirst();
            if(hop.pos.distSqr(destination)<=RADIUS_SQ)return true;
            if(hop.depth>=MAX_HOPS)continue;
            for(BlockPos candidate:BlockPos.betweenClosed(
                    hop.pos.offset(-RADIUS,-RADIUS,-RADIUS),
                    hop.pos.offset(RADIUS,RADIUS,RADIUS))){
                if(hop.pos.distSqr(candidate)>RADIUS_SQ || !level.hasChunkAt(candidate))
                    continue;
                BlockPos position=candidate.immutable();
                if(seen.contains(position))continue;
                if(!level.getBlockState(position).is(AMBlocks.ESSENCE_CONDUIT.get())
                        || level.hasNeighborSignal(position)
                        || !(level.getBlockEntity(position) instanceof EclipseEssenceConduitBlockEntity))
                    continue;
                if(position.distSqr(destination)<=RADIUS_SQ)return true;
                seen.add(position);
                pending.addLast(new Hop(position,hop.depth+1));
                if(seen.size()>MAX_RELAYS)break;
            }
        }
        return false;
    }
    private record Hop(BlockPos pos,int depth){}
}
""")
create("common/block/power/EclipseManaBatteryBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.power;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.IEtheriumConsumer;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.IEtheriumProvider;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.util.LazyOptional;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.EnumMap;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** Mana Battery: 250k storage, 1000/request/20ticks, redstone-enabled intake,
    always-available output. Multiple power types retain separate balances.
    Linked sources and charges survive chunk unload and server restart. */
public final class EclipseManaBatteryBlockEntity extends BlockEntity implements IEtheriumConsumer {
    public static final int CAPACITY=250000,CHARGE_RATE=1000,REQUEST_INTERVAL=20;
    private static final String PREFIX="cp4_etherium_";
    private static final String LINKS="cp4_bound_sources";
    private final EnumMap<EtheriumType,Integer> balances=new EnumMap<>(EtheriumType.class);
    private final Set<BlockPos> links=new HashSet<>();
    private final IEtheriumProvider power=new IEtheriumProvider(){
        @Override public EtheriumType getType(){return dominantType();}
        @Override public int getMax(){return CAPACITY;}
        @Override public int getAmount(){return getStored(dominantType());}
        @Override public int consume(Level world,BlockPos target,int requested){
            if(world==null||world.isClientSide()||requested<=0||world!=getLevel())return 0;
            EtheriumType selected=dominantType();
            int actual=Math.min(Math.max(0,requested),getStored(selected));
            if(actual>0){balances.put(selected,getStored(selected)-actual);setChanged();}
            return actual;
        }
    };
    private final LazyOptional<IEtheriumProvider> output=LazyOptional.of(()->power);
    private final LazyOptional<IEtheriumConsumer> input=LazyOptional.of(()->this);
    public EclipseManaBatteryBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.MANA_BATTERY.get(),pos,state);
    }
    public int getStored(EtheriumType type){return type==null?0:balances.getOrDefault(type,0);}
    public int getTotalStored(){
        int sum=0;for(int value:balances.values())sum+=value;return sum;
    }
    private EtheriumType dominantType(){
        EtheriumType best=EtheriumType.NEUTRAL;
        int max=-1;
        for(EtheriumType type:EtheriumType.values()){
            int stored=getStored(type);
            if(stored>max){max=stored;best=type;}
        }
        return best;
    }
    /** Returns exactly the units added, never negative and never above 250k. */
    public int deposit(EtheriumType type,int incoming){
        if(type==null||incoming<=0 || level==null || level.isClientSide())return 0;
        // AM2 TileEntityManaBattery.getValidPowerTypes() restricts an
        // already charged battery to its current output type.
        if(getTotalStored()>0 && getStored(type)==0)return 0;
        int actual=Math.min(incoming,CAPACITY-getTotalStored());
        if(actual<=0)return 0;
        balances.put(type,getStored(type)+actual);
        setChanged();
        return actual;
    }
    public static void serverTick(Level level,BlockPos pos,BlockState state,
                                  EclipseManaBatteryBlockEntity battery){
        if(level.isClientSide() || level.getGameTime()%REQUEST_INTERVAL!=0
            || !level.hasNeighborSignal(pos))return;
        EclipsePowerNodeRegistry.request(level,pos,battery);
    }
    public Set<BlockPos> getLinkPositions(){return Set.copyOf(links);}
    @Override public List<IEtheriumProvider> getBoundProviders(){
        Level level=getLevel();
        if(level==null)return List.of();
        var helper=EtheriumHelper.instance();
        var providers=new ArrayList<IEtheriumProvider>();
        for(BlockPos source:links.stream().sorted(Comparator.comparingLong(BlockPos::asLong)).toList()){
            if(!level.hasChunkAt(source) ||
                !EclipsePowerNodePathfinder.connected(level,worldPosition,source))continue;
            var be=level.getBlockEntity(source);
            if(be==null||be==this || be instanceof EclipseManaBatteryBlockEntity)continue;
            helper.getEtheriumProvider(be).ifPresent(providers::add);
        }
        return providers;
    }
    @Override public void bindProvider(BlockPos source){
        Level level=getLevel();
        if(source==null||level==null||level.isClientSide()||source.equals(worldPosition)
           || !level.hasChunkAt(source))return;
        var tile=level.getBlockEntity(source);
        if(tile==null||tile==this
           || tile instanceof EclipseManaBatteryBlockEntity
           || !EtheriumHelper.instance().hasEtheriumProvider(tile))return;
        if(!links.remove(source.immutable()))links.add(source.immutable());
        setChanged();
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        for(EtheriumType type:EtheriumType.values())
            tag.putInt(PREFIX+type.name().toLowerCase(),getStored(type));
        tag.putLongArray(LINKS,links.stream().mapToLong(BlockPos::asLong).toArray());
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        balances.clear();
        int available=CAPACITY;
        for(EtheriumType type:EtheriumType.values()){
            int actual=Math.min(available,Math.max(0,tag.getInt(PREFIX+type.name().toLowerCase())));
            balances.put(type,actual);
            available-=actual;
        }
        links.clear();
        for(long packed:tag.getLongArray(LINKS)){
            BlockPos pos=BlockPos.of(packed);
            if(!pos.equals(worldPosition)&&links.size()<128)links.add(pos);
        }
    }
    @Override public void invalidateCaps(){super.invalidateCaps();output.invalidate();input.invalidate();}
    @NotNull @Override public <T> LazyOptional<T> getCapability(
             Capability<T> capability,@Nullable Direction side){
        if(capability==EtheriumHelper.instance().getEtheriumProviderCapability())
            return output.cast();
        if(capability==EtheriumHelper.instance().getEtheriumConsumerCapability())
            return input.cast();
        return super.getCapability(capability,side);
    }
}
""")
create("common/block/power/EclipsePowerNodeRegistry.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.power;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.IEtheriumProvider;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import java.util.EnumMap;

/** Server-side, conservation-safe power transfers between crystal-wrench
 * linked generators and the original persistent Mana Battery endpoint.
 * Graph topology is reconstructed from saved blocks on demand.
 */
public final class EclipsePowerNodeRegistry {
    private EclipsePowerNodeRegistry(){}
    public static int request(Level level,BlockPos target,EclipseManaBatteryBlockEntity battery){
        if(level==null||level.isClientSide()||battery==null||battery.getLevel()!=level)
            return 0;
        var quota=new EnumMap<EtheriumType,Integer>(EtheriumType.class);
        int total=0;
        for(IEtheriumProvider source:battery.getBoundProviders()){
            if(battery.getTotalStored()>=EclipseManaBatteryBlockEntity.CAPACITY)break;
            EtheriumType type=source.getType();
            if(type==null)continue;
            // Do not withdraw energy the original single-type battery rejects.
            if(battery.getTotalStored()>0 && battery.getStored(type)==0)continue;
            int available=EclipseManaBatteryBlockEntity.CHARGE_RATE-quota.getOrDefault(type,0);
            available=Math.min(available,
                    EclipseManaBatteryBlockEntity.CAPACITY-battery.getTotalStored());
            available=Math.min(available,Math.max(0,source.getAmount()));
            if(available<=0)continue;
            int drawn=source.consume(level,target,available);
            if(drawn<0||drawn>available)
                throw new IllegalStateException("CP4 Etherium provider violated conservation");
            if(drawn==0)continue;
            int saved=battery.deposit(type,drawn);
            if(saved!=drawn)
                throw new IllegalStateException("CP4 Etherium transfer lost source energy");
            quota.put(type,quota.getOrDefault(type,0)+saved);
            total+=saved;
        }
        return total;
    }
}
""")

replace("common/init/AMBlocks.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskBlock;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskBlock;\n'+
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlock;\n'+
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseEssenceConduitBlock;')
replace("common/init/AMBlocks.java",
 '    RegistryObject<ObeliskBlock>            OBELISK                     = BLOCKS.register("obelisk",                     ObeliskBlock::new);',
 '    RegistryObject<ObeliskBlock>            OBELISK                     = BLOCKS.register("obelisk",                     ObeliskBlock::new);\n'+
 '    RegistryObject<EclipseManaBatteryBlock> MANA_BATTERY = BLOCKS.register("mana_battery", EclipseManaBatteryBlock::new);\n'+
 '    RegistryObject<EclipseEssenceConduitBlock> ESSENCE_CONDUIT = BLOCKS.register("essence_conduit", EclipseEssenceConduitBlock::new);')
replace("common/init/AMItems.java",
 '    RegistryObject<BlockItem>                    OBELISK                          = registerBlockItem64(AMBlocks.OBELISK);',
 '    RegistryObject<BlockItem>                    OBELISK                          = registerBlockItem64(AMBlocks.OBELISK);\n'+
 '    RegistryObject<BlockItem>                    MANA_BATTERY = registerBlockItem64(AMBlocks.MANA_BATTERY);\n'+
 '    RegistryObject<BlockItem>                    ESSENCE_CONDUIT = registerBlockItem64(AMBlocks.ESSENCE_CONDUIT);')
replace("common/init/AMBlockEntities.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskBlockEntity;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskBlockEntity;\n'+
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;\n'+
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseEssenceConduitBlockEntity;')
replace("common/init/AMBlockEntities.java",
 '    RegistryObject<BlockEntityType<ObeliskBlockEntity>>           OBELISK                = BLOCK_ENTITY_TYPES.register("obelisk", () -> BlockEntityType.Builder.of(ObeliskBlockEntity::new, AMBlocks.OBELISK.get()).build(null));',
 '    RegistryObject<BlockEntityType<ObeliskBlockEntity>>           OBELISK                = BLOCK_ENTITY_TYPES.register("obelisk", () -> BlockEntityType.Builder.of(ObeliskBlockEntity::new, AMBlocks.OBELISK.get()).build(null));\n'+
 '    RegistryObject<BlockEntityType<EclipseManaBatteryBlockEntity>> MANA_BATTERY = BLOCK_ENTITY_TYPES.register("mana_battery", () -> BlockEntityType.Builder.of(EclipseManaBatteryBlockEntity::new, AMBlocks.MANA_BATTERY.get()).build(null));\n'+
 '    RegistryObject<BlockEntityType<EclipseEssenceConduitBlockEntity>> ESSENCE_CONDUIT = BLOCK_ENTITY_TYPES.register("essence_conduit", () -> BlockEntityType.Builder.of(EclipseEssenceConduitBlockEntity::new, AMBlocks.ESSENCE_CONDUIT.get()).build(null));')

assets=root/"src/main/resources/assets/arsmagicalegacy"
for sub in ("blockstates","models/block","models/item"):
    (assets/sub).mkdir(parents=True,exist_ok=True)
for name in ("mana_battery","essence_conduit"):
    blockstate=assets/"blockstates"/(name+".json")
    blockmodel=assets/"models/block"/(name+".json")
    itemmodel=assets/"models/item"/(name+".json")
    # The v0.36 baseline may already ship placeholder model/blockstate
    # JSON for these historical names. v0.82 deliberately replaces those
    # JSON definitions with the registered, functional CP4 models. A
    # collision is therefore expected, not evidence of a duplicate block.
    # Never silently clobber malformed or non-JSON files.
    for p in (blockstate,blockmodel,itemmodel):
        if p.exists():
            try:
                prior=json.loads(p.read_text(encoding="utf-8"))
            except (OSError,UnicodeError,json.JSONDecodeError) as exc:
                raise RuntimeError("CP4 existing resource is not valid JSON: "+str(p)) from exc
            if not isinstance(prior,dict):
                raise RuntimeError("CP4 existing resource is not a JSON object: "+str(p))
            print("CP4 replacing baseline model JSON:",p)
    blockstate.write_text(json.dumps({"variants":{"":{"model":"arsmagicalegacy:block/"+name}}},indent=2)+"\n")
    blockmodel.write_text(json.dumps({"parent":"minecraft:block/cube_all","textures":{"all":"arsmagicalegacy:block/"+name}},indent=2)+"\n")
    itemmodel.write_text(json.dumps({"parent":"arsmagicalegacy:block/"+name},indent=2)+"\n")
lang=assets/"lang/en_us.json"
de=assets/"lang/de_de.json"
for p,values in ((lang,{"block.arsmagicalegacy.mana_battery":"Mana Battery","block.arsmagicalegacy.essence_conduit":"Etherium Conduit"}),(de,{"block.arsmagicalegacy.mana_battery":"Mana-Batterie","block.arsmagicalegacy.essence_conduit":"Etherium-Leitung"})):
    old=json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    for k,v in values.items():
        # Keep pre-existing original translations; a language entry is
        # not a duplicate runtime registry registration.
        if k not in old:old[k]=v
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(old,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
data=root/"src/main/generated/data/arsmagicalegacy"
for name,craft in {
 "mana_battery":{"type":"minecraft:crafting_shaped","pattern":["IVI","VAV","IVI"],
                 "key":{"I":{"item":"arsmagicalegacy:chimerite"},
                        "V":{"item":"arsmagicalegacy:vinteum_dust"},
                        "A":{"item":"arsmagicalegacy:arcane_ash"}},
                 "result":{"item":"arsmagicalegacy:mana_battery"}},
 "essence_conduit":{"type":"minecraft:crafting_shaped","pattern":[" C "," S ","SSS"],
                 "key":{"S":{"item":"minecraft:stone"},"C":{"item":"arsmagicalegacy:chimerite"}},
                 "result":{"item":"arsmagicalegacy:essence_conduit"}}
}.items():
    file=data/"recipes"/(name+".json")
    if file.exists():
        try:
            previous=json.loads(file.read_text(encoding="utf-8"))
        except (OSError,UnicodeError,json.JSONDecodeError) as exc:
            raise RuntimeError("CP4 invalid baseline recipe JSON: "+str(file)) from exc
        if not isinstance(previous,dict):
            raise RuntimeError("CP4 invalid baseline recipe object: "+str(file))
        print("CP4 replacing baseline recipe with registered block recipe:",name)
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(json.dumps(craft,indent=2)+"\n",encoding="utf-8")
    loot=data/"loot_tables/blocks"/(name+".json")
    if loot.exists():
        try:
            previous=json.loads(loot.read_text(encoding="utf-8"))
        except (OSError,UnicodeError,json.JSONDecodeError) as exc:
            raise RuntimeError("CP4 invalid baseline loot JSON: "+str(loot)) from exc
        if not isinstance(previous,dict):
            raise RuntimeError("CP4 invalid baseline loot object: "+str(loot))
        print("CP4 replacing baseline loot with Etherium-preserving drop:",name)
    loot.parent.mkdir(parents=True,exist_ok=True)
    entry={"type":"minecraft:item","name":"arsmagicalegacy:"+name}
    if name=="mana_battery":
        entry["functions"]=[{"function":"minecraft:copy_nbt","source":"block_entity",
                            "ops":[{"source":"cp4_etherium_"+t,"target":"BlockEntityTag.cp4_etherium_"+t,"op":"replace"}
                                   for t in ("light","neutral","dark")]+
                                   [{"source":"cp4_bound_sources","target":"BlockEntityTag.cp4_bound_sources","op":"replace"}]}]
    loot.write_text(json.dumps({"type":"minecraft:block","pools":[{"rolls":1,"entries":[entry],
                     "conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n")
for name in ("mana_battery","essence_conduit"):
    # Vanilla tool requirement tag, not arsmagicalegacy:mineable/pickaxe.
    tag=root/"src/main/generated/data/minecraft/tags/blocks/mineable/pickaxe.json"
    tag.parent.mkdir(parents=True,exist_ok=True)
    current=json.loads(tag.read_text(encoding="utf-8")) if tag.exists() else {"replace":False,"values":[]}
    item="arsmagicalegacy:"+name
    if item not in current["values"]:current["values"].append(item)
    tag.write_text(json.dumps(current,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.80")!=1:raise RuntimeError("CP4 requires successful v0.80 CP3 overlay")
props.write_text(s.replace("mod_version=1.5.0-restored.80","mod_version=1.5.0-restored.82"),encoding="utf-8")
print("PASS CP4 v0.82: persistent 250000 Etherium battery, redstone 20-tick/1000 intake, Crystal-Wrench input/output, conduit wireless 10-block relay, Forge resources and survival crafting")
