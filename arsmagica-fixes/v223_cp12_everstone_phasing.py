#!/usr/bin/env python3
"""CP12 v2.23 – original Everstone: redstone-triggered 3x3x3 network
phase / solid reconstruction, facade and persistent BlockEntity.
Anchored in user original 1.10.2 jar TileEntityEverstone and BlockEverstone.
Source patch only: this is not a successful Forge build or GameTest.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v223_cp12_everstone_phasing.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def new(rel,data):
 p=src/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("Everstone file already exists: "+rel)
 p.write_text(data,encoding="utf-8")
def swap(rel,old,replacement):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("Everstone anchor drift "+rel+": "+repr(old[:75]))
 p.write_text(s.replace(old,replacement,1),encoding="utf-8")

new("common/block/everstone/EclipseEverstoneBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraft.world.phys.shapes.Shapes;
import org.jetbrains.annotations.Nullable;

/** Original BlockEverstone: phased blocks lose collision, but remain
 * interactable. A Crystal Wrench removes an applied facade; BlockItems
 * set the visual facade without consuming the sample. No world grief.
 */
public final class EclipseEverstoneBlock extends BaseEntityBlock {
    public static final BooleanProperty SOLID=BooleanProperty.create("solid");
    public static final BooleanProperty HAS_FACADE=BooleanProperty.create("has_facade");
    public EclipseEverstoneBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.STONE).strength(3.0f));
        registerDefaultState(stateDefinition.any()
            .setValue(SOLID,true).setValue(HAS_FACADE,false));
    }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder){
        builder.add(SOLID,HAS_FACADE);
    }
    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}
    @Override public VoxelShape getCollisionShape(BlockState state,BlockGetter level,
            BlockPos pos,CollisionContext context){
        return state.getValue(SOLID)?Shapes.block():Shapes.empty();
    }
    @Nullable @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseEverstoneBlockEntity(pos,state);
    }
    @Nullable @Override public <T extends BlockEntity> BlockEntityTicker<T>
            getTicker(Level level,BlockState state,BlockEntityType<T> type){
        return level.isClientSide()?null:createTickerHelper(type,AMBlockEntities.EVERSTONE.get(),
            EclipseEverstoneBlockEntity::serverTick);
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
                 Player player,InteractionHand hand,BlockHitResult hit){
        ItemStack held=player.getItemInHand(hand);
        if(level.getBlockEntity(pos) instanceof EclipseEverstoneBlockEntity be){
            if(held.is(AMItems.CRYSTAL_WRENCH.get())){
                if(!level.isClientSide())be.setFacade(null);
                return InteractionResult.sidedSuccess(level.isClientSide());
            }
            if(held.getItem() instanceof BlockItem item && item.getBlock()!=this){
                BlockState candidate=item.getBlock().defaultBlockState();
                // Do not reproduce inventory/BE data or self-referential facades.
                if(candidate.hasBlockEntity()||candidate.isAir())return InteractionResult.PASS;
                if(!level.isClientSide())be.setFacade(candidate);
                return InteractionResult.sidedSuccess(level.isClientSide());
            }
        }
        return InteractionResult.PASS;
    }
    @Override public void onPlace(BlockState state,Level level,BlockPos pos,
        BlockState old,boolean moved){
        super.onPlace(state,level,pos,old,moved);
        if(!level.isClientSide()&&!old.is(this))
            EclipseEverstoneBlockEntity.requestRecheck(level,pos);
    }
    @Override public void onRemove(BlockState state,Level level,BlockPos pos,
                BlockState next,boolean moved){
        super.onRemove(state,level,pos,next,moved);
        if(!level.isClientSide()&&!next.is(this))
            for(int dx=-1;dx<=1;dx++)for(int dy=-1;dy<=1;dy++)
            for(int dz=-1;dz<=1;dz++){
                if(dx!=0||dy!=0||dz!=0)
                    EclipseEverstoneBlockEntity.requestRecheck(level,pos.offset(dx,dy,dz));
            }
    }
}
""")

new("common/block/everstone/EclipseEverstoneBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.Blocks;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.Set;

/** TileEntityEverstone contract from the user's original JAR:
 * 26 adjacent Everstones form an activation network; each directly powered
 * node activates connected loaded nodes; removal of power reconstructs.
 * BFS with hard cap prevents recursive stack overflow / chunk loading.
 *
 * RECONSTRUCT_TICKS is a modern port default (100), not asserted to equal
 * the user's historical AMConfig.getEverstoneRepairRate() setting.
 */
public final class EclipseEverstoneBlockEntity extends BlockEntity {
    public static final int RECONSTRUCT_TICKS=100;
    public static final int MAX_NETWORK_NODES=2048;
    private int reconstructTimer;
    private boolean poweredFromEverstone;
    private boolean poweredFromRedstone;
    private boolean lastDirectPower;
    private BlockState facade;
    private CompoundTag pendingFacade;

    public EclipseEverstoneBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.EVERSTONE.get(),pos,state);
    }
    public int reconstructTimer(){return reconstructTimer;}
    public boolean isSolid(){return reconstructTimer<=0;}
    public boolean poweredFromRedstone(){return poweredFromRedstone;}
    public boolean poweredFromEverstone(){return poweredFromEverstone;}
    public BlockState facade(){return facade;}
    public void setFacade(BlockState newFacade){
        if(newFacade!=null&&(newFacade.hasBlockEntity()||newFacade.isAir()
              ||newFacade.getBlock() instanceof EclipseEverstoneBlock))
            return;
        facade=newFacade;
        sync();
    }
    private void sync(){
        setChanged();
        if(level instanceof ServerLevel server && server.hasChunkAt(worldPosition)){
            BlockState old=getBlockState();
            if(old.getBlock() instanceof EclipseEverstoneBlock){
                BlockState updated=old
                    .setValue(EclipseEverstoneBlock.SOLID,isSolid())
                    .setValue(EclipseEverstoneBlock.HAS_FACADE,facade!=null);
                if(!old.equals(updated))server.setBlock(worldPosition,updated,3);
                else server.sendBlockUpdated(worldPosition,old,old,3);
            }
        }
    }
    public static void requestRecheck(Level level,BlockPos pos){
        if(level instanceof ServerLevel server && server.hasChunkAt(pos)
            &&server.getBlockEntity(pos) instanceof EclipseEverstoneBlockEntity be)
            be.reconcileNetwork(server);
    }
    /** Recompute whole *loaded* connected component from direct redstone
     * roots, not from stale neighbor boolean (which would latch cycles).
     * If the component exceeds budget, fail closed to a solid state.
     */
    private void reconcileNetwork(ServerLevel server){
        ArrayDeque<BlockPos> pending=new ArrayDeque<>();
        Set<BlockPos> visited=new HashSet<>();
        ArrayList<EclipseEverstoneBlockEntity> nodes=new ArrayList<>();
        pending.add(worldPosition);
        boolean overflow=false;
        boolean anyPower=false;
        int nodesChecked=0;
        while(!pending.isEmpty()){
            BlockPos current=pending.removeFirst();
            if(!visited.add(current))continue;
            if(!server.hasChunkAt(current))continue;
            if(!(server.getBlockEntity(current) instanceof EclipseEverstoneBlockEntity be))
                continue;
            if(++nodesChecked>MAX_NETWORK_NODES){overflow=true;break;}
            nodes.add(be);
            if(server.getBestNeighborSignal(current)>0)anyPower=true;
            for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)
            for(int z=-1;z<=1;z++){
                if(x==0&&y==0&&z==0)continue;
                BlockPos next=current.offset(x,y,z);
                if(!visited.contains(next)&&server.hasChunkAt(next)
                    &&server.getBlockState(next).getBlock() instanceof EclipseEverstoneBlock)
                    pending.add(next);
            }
        }
        boolean enabled=anyPower&&!overflow;
        for(EclipseEverstoneBlockEntity be:nodes){
            boolean directlyPowered=server.getBestNeighborSignal(be.worldPosition)>0;
            boolean linked=enabled&&!directlyPowered;
            boolean changed=be.poweredFromRedstone!=directlyPowered
                ||be.poweredFromEverstone!=linked
                ||(enabled&&be.reconstructTimer!=RECONSTRUCT_TICKS);
            be.poweredFromRedstone=directlyPowered;
            be.lastDirectPower=directlyPowered;
            be.poweredFromEverstone=linked;
            if(enabled)be.reconstructTimer=RECONSTRUCT_TICKS;
            if(changed)be.sync();
        }
    }
    public static void serverTick(Level level,BlockPos pos,BlockState state,
                        EclipseEverstoneBlockEntity be){
        if(!(level instanceof ServerLevel server))return;
        // Each Everstone detects a changed local redstone input.
        // Do not propagate on every tick of an unchanged active network.
        boolean direct=server.getBestNeighborSignal(pos)>0;
        if(direct!=be.lastDirectPower){
                        be.reconcileNetwork(server);
        }
        if(server.getGameTime()%20==Math.floorMod(pos.hashCode(),20)){
            // Handles adjacency, chunk reload and other network topology changes.
            boolean neighborPhased=false;
            for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)
            for(int z=-1;z<=1;z++){
                if(x==0&&y==0&&z==0)continue;
                BlockPos n=pos.offset(x,y,z);
                if(server.hasChunkAt(n)
                    &&server.getBlockEntity(n) instanceof EclipseEverstoneBlockEntity other
                    &&(other.poweredFromRedstone||other.poweredFromEverstone)){
                    neighborPhased=true;break;
                }
            }
            if((neighborPhased!=be.poweredFromEverstone&&!direct)
                ||server.getGameTime()%200==Math.floorMod(pos.hashCode(),200)){
                                be.reconcileNetwork(server);
            }
        }
        if(be.reconstructTimer>0&&!be.poweredFromRedstone&&!be.poweredFromEverstone){
            be.reconstructTimer--;
            if(be.reconstructTimer==0)be.sync();
            else if(be.reconstructTimer%20==0)be.setChanged();
        }
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        tag.putInt("reconstructTimer",reconstructTimer);
        tag.putBoolean("poweredFromEverstone",poweredFromEverstone);
        tag.putBoolean("poweredFromRedstone",poweredFromRedstone);
        if(facade!=null)tag.put("facade",NbtUtils.writeBlockState(facade));
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        reconstructTimer=Math.max(0,Math.min(RECONSTRUCT_TICKS,tag.getInt("reconstructTimer")));
        poweredFromEverstone=tag.getBoolean("poweredFromEverstone");
        poweredFromRedstone=tag.getBoolean("poweredFromRedstone");
        lastDirectPower=poweredFromRedstone;
        facade=null;
        pendingFacade=tag.contains("facade",10)?tag.getCompound("facade").copy():null;
        restoreFacade();
    }
    @Override public void onLoad(){
        super.onLoad();
        restoreFacade();
    }
    private void restoreFacade(){
        if(level==null||pendingFacade==null)return;
        BlockState candidate=NbtUtils.readBlockState(level.holderLookup(Registries.BLOCK),pendingFacade);
        pendingFacade=null;
        if(!candidate.isAir()&&!candidate.hasBlockEntity()
            &&!(candidate.getBlock() instanceof EclipseEverstoneBlock))
            facade=candidate;
    }
    @Override public CompoundTag getUpdateTag(){return saveWithoutMetadata();}
    @Override public ClientboundBlockEntityDataPacket getUpdatePacket(){
        return ClientboundBlockEntityDataPacket.create(this);
    }
}
""")

swap("common/init/AMBlocks.java",
    '    RegistryObject<OcculusBlock>            OCCULUS',
    '''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlock> EVERSTONE =
        BLOCKS.register("everstone", com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlock::new);
    RegistryObject<OcculusBlock>            OCCULUS''')
swap("common/init/AMBlockEntities.java",
    '    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE',
    '''    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlockEntity>> EVERSTONE =
        BLOCK_ENTITY_TYPES.register("everstone", () -> BlockEntityType.Builder.of(
            com.github.minecraftschurlimods.arsmagicalegacy.common.block.everstone.EclipseEverstoneBlockEntity::new,
            AMBlocks.EVERSTONE.get()).build(null));
    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE''')
swap("common/init/AMItems.java",
    '    RegistryObject<InfinityOrbItem>              INFINITY_ORB',
    '''    RegistryObject<BlockItem> EVERSTONE =
        ITEMS.register("everstone", () -> new BlockItem(AMBlocks.EVERSTONE.get(),ITEM_64));
    RegistryObject<InfinityOrbItem>              INFINITY_ORB''')
# A placeholder texture; full rendering of arbitrary facade belongs to CP14.
assets=root/"src/main/resources/assets/arsmagicalegacy"
for rel,value in {
 "blockstates/everstone.json":{
    "variants":{
        "solid=true,has_facade=false":{"model":"arsmagicalegacy:block/everstone"},
        "solid=false,has_facade=false":{"model":"arsmagicalegacy:block/everstone"},
        "solid=true,has_facade=true":{"model":"arsmagicalegacy:block/everstone"},
        "solid=false,has_facade=true":{"model":"arsmagicalegacy:block/everstone"}}},
 "models/block/everstone.json":{"parent":"minecraft:block/cube_all",
    "textures":{"all":"arsmagicalegacy:block/everstone"}},
 "models/item/everstone.json":{"parent":"arsmagicalegacy:block/everstone"}
}.items():
 p=assets/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("Everstone resource exists: "+rel)
 p.write_text(json.dumps(value,indent=2)+"\n",encoding="utf-8")
# This exact 16x16 PNG was extracted from the user-provided 1.10.2 JAR.
import base64
texture=assets/"textures/block/everstone.png"
texture.parent.mkdir(parents=True,exist_ok=True)
if texture.exists():raise RuntimeError("Original Everstone texture collision")
texture.write_bytes(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAAadEVYdFNvZnR3YXJlAFBhaW50Lk5FVCB2My41LjExR/NCNwAAASJJREFUOE9lkutqwkAQRvc5C4o20cTcNrcm1WAFfxVE8JF7li8Mi4XjMvPNLe6O2yXlZpcZuMmxgY9Nyvk/6tLMQ1b0xj4thSnbfa40RJeXw+ehOuQezICymTiJClwZrvKz7y+c4nhqY+VUDTEorh2WYfqBul3DGAaNQQlQ1KPrxgXG+Ubl43n7fSzkSSGMAlKa7hvRzZc7KJuT2PN19/256c5SQApp1DiKFFMbwGAOMCFWqAwT+FFND8L0IKxpMExXzccgQW4osB6cMrgN/QF9pEJkrxMARwF9Li34XBRc9VZaKKCT/hlwp0X9JVv3yCgey1ySw8Pp+t/g7eBNDA+nZ49BsQXRsmgpFF2XT4sVI1HLZ1EMF2+vVlpbbVg0uEn5B005UojqBAg0AAAAAElFTkSuQmCC"))
loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/blocks/everstone.json"
loot.parent.mkdir(parents=True,exist_ok=True)
if loot.exists():raise RuntimeError("Everstone loot exists")
loot.write_text(json.dumps({"type":"minecraft:block","pools":[{"rolls":1,
 "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:everstone"}]}]},indent=2)+"\n")
for loc,name in (("en_us","Everstone"),("de_de","Ewigstein")):
 p=assets/"lang"/(loc+".json")
 d=json.loads(p.read_text(encoding="utf-8"))
 d["block.arsmagicalegacy.everstone"]=name
 d["item.arsmagicalegacy.everstone"]=name
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.222")!=1:raise RuntimeError("CP12 v2.23 requires v2.22")
props.write_text(s.replace("mod_version=1.5.0-restored.222",
                           "mod_version=1.5.0-restored.223"),encoding="utf-8")
print("CP12 v2.23 Everstone registered, connected redstone phasing/reconstruction, facade-NBT source-only")
