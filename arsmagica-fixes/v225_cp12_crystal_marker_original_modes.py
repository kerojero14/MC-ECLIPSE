#!/usr/bin/env python3
"""CP12 v2.25 – original 9-way Crystal Marker state, filters, priority,
owner-independent 20-block Flicker Habitat linking and persisted NBT.
Historical 1.10.2 bytecode: BlockCrystalMarker.crystalMarkerTypes[0..8],
TileEntityCrystalMarker filterItems[9], cyclePriority() % 10,
linkToHabitat() <=400 distance squared. Active 9-mode operator transfer
and the Spell Export subclass remain UNSUPPORTED, do not call CP12 done.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v225_cp12_crystal_marker_original_modes.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def new(rel,code):
 p=src/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("Crystal Marker collision: "+rel)
 p.write_text(code,encoding="utf-8")
def swap(rel,old,replace):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("Crystal Marker source drift "+rel+": "+repr(old[:90]))
 p.write_text(s.replace(old,replace,1),encoding="utf-8")

new("common/block/crystal/EclipseCrystalMarkerBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

/** 0 Import, 1 Export, 2 Like Export, 3 Set Export,
 * 4 Regulate Export, 5 Regulate Multi, 6 Set Import, 7 Final,
 * 8 Spell Export. Nine subtypes of ONE original marker block.
 */
public final class EclipseCrystalMarkerBlock extends BaseEntityBlock {
    public static final IntegerProperty TYPE=IntegerProperty.create("type",0,8);
    public static final DirectionProperty FACING=DirectionProperty.create("facing");
    public EclipseCrystalMarkerBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.AMETHYST_BLOCK)
            .noOcclusion().strength(1.0f));
        registerDefaultState(stateDefinition.any()
            .setValue(TYPE,0).setValue(FACING,Direction.UP));
    }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> b){
        b.add(TYPE,FACING);
    }
    public static boolean isInputMarker(int type){
        return type==0||type==5||type==6||type==8;
    }
    public static boolean isOutputMarker(int type){
        return type==1||type==2||type==3||type==4
            ||type==5||type==7||type==8;
    }
    public static boolean hasFilters(int type){
        return type==3||type==4||type==5||type==6;
    }
    @Override public RenderShape getRenderShape(BlockState s){return RenderShape.MODEL;}
    @Override public VoxelShape getShape(BlockState s,BlockGetter l,BlockPos p,
                                         CollisionContext c){
        return Block.box(3,0,3,13,12,13);
    }
    @Override public VoxelShape getCollisionShape(BlockState s,BlockGetter l,BlockPos p,
                                                   CollisionContext c){return Shapes.empty();}
    @Nullable @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseCrystalMarkerBlockEntity(pos,state);
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
                Player player,InteractionHand hand,BlockHitResult hit){
        if(!(level.getBlockEntity(pos) instanceof EclipseCrystalMarkerBlockEntity be))
            return InteractionResult.PASS;
        ItemStack held=player.getItemInHand(hand);
        // Wrench linking is handled by the global two-point event (marker/habitat).
        if(held.is(AMItems.CRYSTAL_WRENCH.get())){
            if(player.isShiftKeyDown()){
                if(!level.isClientSide())be.cyclePriority();
                return InteractionResult.sidedSuccess(level.isClientSide());
            }
            return InteractionResult.PASS;
        }
        if(!hasFilters(state.getValue(TYPE)))return InteractionResult.PASS;
        if(level.isClientSide())return InteractionResult.SUCCESS;
        if(player.isShiftKeyDown()&&held.isEmpty()){
            ItemStack removed=be.removeLastFilter();
            if(!removed.isEmpty()&&!player.getInventory().add(removed))
                player.drop(removed,false);
            return InteractionResult.CONSUME;
        }
        if(!held.isEmpty()&&be.addFilter(held)){
            if(!player.getAbilities().instabuild)held.shrink(1);
            return InteractionResult.CONSUME;
        }
        return InteractionResult.PASS;
    }
}
""")

new("common/item/EclipseCrystalMarkerItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlock;
import net.minecraft.core.Direction;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

/** Preserve all nine historical ItemBlockCrystalMarker metadata variants
 * using a 1.20.1-safe NBT subtype instead of nine duplicate registry IDs.
 */
public final class EclipseCrystalMarkerItem extends BlockItem {
    public EclipseCrystalMarkerItem(EclipseCrystalMarkerBlock block){
        super(block,new Properties().stacksTo(64));
    }
    public static ItemStack variant(EclipseCrystalMarkerItem item,int type){
        ItemStack stack=new ItemStack(item);
        stack.getOrCreateTag().putInt("cp12MarkerType",Math.max(0,Math.min(8,type)));
        return stack;
    }
    @Nullable @Override protected BlockState getPlacementState(BlockPlaceContext context){
        BlockState state=super.getPlacementState(context);
        if(state==null)return null;
        ItemStack held=context.getItemInHand();
        int type=held.hasTag()?held.getTag().getInt("cp12MarkerType"):0;
        return state.setValue(EclipseCrystalMarkerBlock.TYPE,Math.max(0,Math.min(8,type)))
                    .setValue(EclipseCrystalMarkerBlock.FACING,context.getClickedFace());
    }
}
""")

new("common/block/crystal/EclipseCrystalMarkerBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.items.ItemStackHandler;

/** Original TileEntityCrystalMarker's nine-slot physical filters, priority
 * modulo 10, face, marker mode and at most 20-block habitat link.
 * No synthetic inventory automation: original IInventory prevented
 * direct sided insertion/extraction, so only players configure filters.
 */
public final class EclipseCrystalMarkerBlockEntity extends BlockEntity {
    public static final int FILTER_SIZE=9;
    public static final double MAX_HABITAT_DISTANCE_SQ=400d;
    private final ItemStackHandler filters=new ItemStackHandler(FILTER_SIZE){
        @Override protected void onContentsChanged(int slot){sync();}
    };
    private int priority;
    private BlockPos habitatPos;
    public EclipseCrystalMarkerBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.CRYSTAL_MARKER.get(),pos,state);
    }
    public int type(){return getBlockState().getValue(EclipseCrystalMarkerBlock.TYPE);}
    public int priority(){return priority;}
    public void cyclePriority(){priority=(priority+1)%10;sync();}
    public ItemStackHandler filters(){return filters;}
    public boolean hasFilters(){
        for(int i=0;i<FILTER_SIZE;i++)if(!filters.getStackInSlot(i).isEmpty())return true;
        return false;
    }
    public boolean filterHasItem(ItemStack stack){
        if(!hasFilters())return true;
        for(int i=0;i<FILTER_SIZE;i++)
            if(ItemStack.isSameItemSameTags(filters.getStackInSlot(i),stack))return true;
        return false;
    }
    public int getFilterCount(ItemStack stack){
        int sum=0;
        for(int i=0;i<FILTER_SIZE;i++){
            ItemStack candidate=filters.getStackInSlot(i);
            if(ItemStack.isSameItemSameTags(candidate,stack))
                sum+=candidate.getCount();
        }
        return sum;
    }
    public boolean addFilter(ItemStack held){
        if(!EclipseCrystalMarkerBlock.hasFilters(type())||held.isEmpty())return false;
        for(int i=0;i<FILTER_SIZE;i++)if(filters.getStackInSlot(i).isEmpty()){
            filters.setStackInSlot(i,held.copyWithCount(1));
            return true;
        }
        return false;
    }
    public ItemStack removeLastFilter(){
        for(int i=FILTER_SIZE-1;i>=0;i--){
            ItemStack old=filters.getStackInSlot(i);
            if(!old.isEmpty()){
                filters.setStackInSlot(i,ItemStack.EMPTY);
                return old;
            }
        }
        return ItemStack.EMPTY;
    }
    public boolean linkHabitat(BlockPos target){
        if(!(level instanceof ServerLevel server)||!server.hasChunkAt(target)
            ||worldPosition.distSqr(target)>MAX_HABITAT_DISTANCE_SQ)return false;
        if(!(server.getBlockEntity(target) instanceof
           com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity))
            return false;
        habitatPos=target.immutable();
        sync();
        return true;
    }
    public BlockPos habitatPos(){return habitatPos;}
    public boolean hasLiveHabitat(){
        return level instanceof ServerLevel server && habitatPos!=null
            &&server.hasChunkAt(habitatPos)
            &&server.getBlockEntity(habitatPos) instanceof
                 com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity;
    }
    private void sync(){
        setChanged();
        if(level instanceof ServerLevel server && server.hasChunkAt(worldPosition))
            server.sendBlockUpdated(worldPosition,getBlockState(),getBlockState(),3);
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        tag.putInt("priority",priority);
        tag.put("filterItems",filters.serializeNBT());
        if(habitatPos!=null)tag.putLong("habitatPos",habitatPos.asLong());
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        priority=Math.floorMod(tag.getInt("priority"),10);
        filters.deserializeNBT(tag.getCompound("filterItems"));
        habitatPos=tag.contains("habitatPos",Tag.TAG_LONG)
            ?BlockPos.of(tag.getLong("habitatPos")):null;
    }
    @Override public CompoundTag getUpdateTag(){return saveWithoutMetadata();}
    @Override public ClientboundBlockEntityDataPacket getUpdatePacket(){
        return ClientboundBlockEntityDataPacket.create(this);
    }
}
""")

new("common/block/crystal/EclipseCrystalMarkerLinkEvents.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Wrench workflow: click marker, then right-click loaded nearby Habitat.
 * Use the server player's own persistent tag; never trust client NBT.
 */
@Mod.EventBusSubscriber(modid="arsmagicalegacy",bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseCrystalMarkerLinkEvents {
    private static final String KEY_POS="cp12PendingMarker";
    private static final String KEY_DIM="cp12PendingMarkerDim";
    @SubscribeEvent public static void onClick(PlayerInteractEvent.RightClickBlock event){
        if(!(event.getEntity() instanceof ServerPlayer player)
            ||!(event.getLevel() instanceof ServerLevel level)
            ||!event.getItemStack().is(AMItems.CRYSTAL_WRENCH.get())
            ||player.isShiftKeyDown())return;
        BlockPos clicked=event.getPos();
        var be=level.getBlockEntity(clicked);
        if(be instanceof EclipseCrystalMarkerBlockEntity){
            player.getPersistentData().putLong(KEY_POS,clicked.asLong());
            player.getPersistentData().putString(KEY_DIM,level.dimension().location().toString());
            player.displayClientMessage(Component.literal("Crystal Marker selected: click Flicker Habitat"),true);
            event.setCancellationResult(InteractionResult.SUCCESS);
            event.setCanceled(true);
            return;
        }
        if(!(be instanceof com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.FlickerHabitatBlockEntity)
            ||!player.getPersistentData().contains(KEY_POS))return;
        BlockPos origin=BlockPos.of(player.getPersistentData().getLong(KEY_POS));
        String dimension=player.getPersistentData().getString(KEY_DIM);
        player.getPersistentData().remove(KEY_POS);
        player.getPersistentData().remove(KEY_DIM);
        boolean success=level.dimension().location().toString().equals(dimension)
            &&level.hasChunkAt(origin)
            &&level.getBlockEntity(origin) instanceof EclipseCrystalMarkerBlockEntity marker
            &&marker.linkHabitat(clicked);
        player.displayClientMessage(Component.literal(success?"Marker linked":"Marker link rejected (maximum 20 blocks)"),true);
        event.setCancellationResult(InteractionResult.SUCCESS);
        event.setCanceled(true);
    }
}
""")

swap("common/init/AMBlocks.java",
     '    RegistryObject<OcculusBlock>            OCCULUS',
     '''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlock> CRYSTAL_MARKER =
        BLOCKS.register("crystal_marker",
            com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlock::new);
    RegistryObject<OcculusBlock>            OCCULUS''')
swap("common/init/AMBlockEntities.java",
     '    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE',
     '''    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlockEntity>> CRYSTAL_MARKER =
        BLOCK_ENTITY_TYPES.register("crystal_marker", () -> BlockEntityType.Builder.of(
            com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlockEntity::new,
            AMBlocks.CRYSTAL_MARKER.get()).build(null));
    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE''')
swap("common/init/AMItems.java",
     '    RegistryObject<InfinityOrbItem>              INFINITY_ORB',
     '''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseCrystalMarkerItem> CRYSTAL_MARKER =
        ITEMS.register("crystal_marker", () -> new com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseCrystalMarkerItem(
            AMBlocks.CRYSTAL_MARKER.get()));
    RegistryObject<InfinityOrbItem>              INFINITY_ORB''')

# One original registry ID and exactly nine NBT type variants in the Creative list.
choice='            event.accept(AMItems.SEER_STONE);'
extra=choice+'''
            for(int markerType=0;markerType<9;markerType++)
                event.accept(com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseCrystalMarkerItem.variant(
                    AMItems.CRYSTAL_MARKER.get(),markerType));'''
swap("common/init/EclipseOriginalCreativeVisibility.java",choice,extra)
assets=root/"src/main/resources/assets/arsmagicalegacy"
variants={}
for facing in ["up","down","north","south","east","west"]:
 for markerType in range(9):
  variants["facing="+facing+",type="+str(markerType)]={"model":"arsmagicalegacy:block/crystal_marker"}
for rel,value in {
 "blockstates/crystal_marker.json":{"variants":variants},
 "models/block/crystal_marker.json":{"parent":"minecraft:block/cube_all",
    "textures":{"all":"minecraft:block/amethyst_block"}},
 "models/item/crystal_marker.json":{"parent":"arsmagicalegacy:block/crystal_marker"}
}.items():
 p=assets/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("Crystal Marker asset duplicate "+rel)
 p.write_text(json.dumps(value,indent=2)+"\n",encoding="utf-8")
for language,base in (("en_us","Crystal Marker"),("de_de","Kristallmarkierung")):
 p=assets/"lang"/(language+".json")
 d=json.loads(p.read_text(encoding="utf-8"))
 d["block.arsmagicalegacy.crystal_marker"]=base
 d["item.arsmagicalegacy.crystal_marker"]=base
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# Intentionally no fabricated Survival recipe: nine historical variants
# require original crafting/upgrade matrix audit.
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.224")!=1:raise RuntimeError("CP12 v2.25 after v2.24")
props.write_text(s.replace("mod_version=1.5.0-restored.224","mod_version=1.5.0-restored.225"),encoding="utf-8")
print("CP12 v2.25 Crystal Marker 9 types, 9 filters, modulo-10 priority and 20-block Habitat link source only, NOT full operator behavior.")
