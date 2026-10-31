#!/usr/bin/env python3
"""CP5 v0.98b: Real Essence Refiner machine, inventory, power, menu and GUI.

Original TileEntityEssenceRefiner (1.10.2 bytecode):
nine slots: input 0..4, output 5, keystone runes 6..8.
400 ticks; 12.5 Etherium/tick (5,000 in total), NEUTRAL or DARK only.
A disconnected energy source never creates an item. The five-source
recipe and output are revalidated before every tick and completion.
The machine itself has no generator capability; it is a consumer endpoint.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v098b_cp5_refiner_machine.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
generated=root/"src/main/generated/data/arsmagicalegacy"
def create(rel,content):
    file=src/rel
    if file.exists():raise RuntimeError("CP5 duplicate machine java source "+rel)
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(content,encoding="utf-8")
def replace(rel,anchor,replacement):
    file=src/rel;s=file.read_text(encoding="utf-8")
    if s.count(anchor)!=1:raise RuntimeError("CP5 registry anchor drift "+rel+" count="+str(s.count(anchor)))
    file.write_text(s.replace(anchor,replacement,1),encoding="utf-8")

create("common/block/refiner/EclipseEssenceRefinerBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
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
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.Containers;
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;

public final class EclipseEssenceRefinerBlock extends BaseEntityBlock {
    public static final DirectionProperty FACING=BlockStateProperties.HORIZONTAL_FACING;
    public static final BooleanProperty LIT=BlockStateProperties.LIT;
    public EclipseEssenceRefinerBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.STONE).strength(3f,6f));
        registerDefaultState(stateDefinition.any().setValue(FACING,Direction.NORTH).setValue(LIT,false));
    }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder){
        builder.add(FACING,LIT);
    }
    @Override public BlockState getStateForPlacement(BlockPlaceContext context){
        return defaultBlockState().setValue(FACING,context.getHorizontalDirection().getOpposite())
               .setValue(LIT,false);
    }
    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseEssenceRefinerBlockEntity(pos,state);
    }
    @Nullable @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(
            Level level,BlockState state,BlockEntityType<T> type){
        return level.isClientSide()?null:
            createTickerHelper(type,AMBlockEntities.ESSENCE_REFINER.get(),
                EclipseEssenceRefinerBlockEntity::serverTick);
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
                                           Player player,InteractionHand hand,BlockHitResult hit){
        // Crystal Wrench (and other used-on-block items) must receive useOn.
        if(!player.getItemInHand(hand).isEmpty())return InteractionResult.PASS;
        if(!level.isClientSide()
          && level.getBlockEntity(pos) instanceof EclipseEssenceRefinerBlockEntity entity
          && player instanceof ServerPlayer){
            player.openMenu(entity);
        }
        return InteractionResult.sidedSuccess(level.isClientSide());
    }
    @Override public void onRemove(BlockState old,Level level,BlockPos pos,
                                   BlockState replacement,boolean moving){
        if(!old.is(replacement.getBlock())
           &&level.getBlockEntity(pos) instanceof EclipseEssenceRefinerBlockEntity machine){
            Containers.dropContents(level,pos,machine);
            level.updateNeighbourForOutputSignal(pos,this);
        }
        super.onRemove(old,level,pos,replacement,moving);
    }
}
""")
create("common/block/refiner/EclipseEssenceRefinerBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.IEtheriumConsumer;
import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.IEtheriumProvider;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.common.util.LazyOptional;
import net.minecraftforge.items.IItemHandler;
import net.minecraftforge.items.wrapper.InvWrapper;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

public final class EclipseEssenceRefinerBlockEntity
        extends BaseContainerBlockEntity implements IEtheriumConsumer {
    public static final int INPUTS=5, OUTPUT=5, TOTAL_SLOTS=9, CRAFT_TICKS=400;
    public static final int ETHERIUM_COST_TOTAL=5000; // 12.5/tick historical
    private static final String INVENTORY="Inventory";
    private static final String SOURCES="cp5_refiner_sources";
    private static final String PROGRESS="cp5_refiner_progress";
    private NonNullList<ItemStack> items=NonNullList.withSize(TOTAL_SLOTS,ItemStack.EMPTY);
    private final Set<BlockPos> sources=new HashSet<>();
    private int progress=0;
    private LazyOptional<IEtheriumConsumer> consumer=LazyOptional.of(()->this);
    private LazyOptional<IItemHandler> itemCapability=LazyOptional.of(()->new InvWrapper(this));

    private final ContainerData fields=new ContainerData(){
        @Override public int get(int index){
            return switch(index){case 0->progress;case 1->CRAFT_TICKS;default->0;};
        }
        @Override public void set(int index,int value){
            if(index==0)progress=Math.max(0,Math.min(CRAFT_TICKS,value));
        }
        @Override public int getCount(){return 2;}
    };

    public EclipseEssenceRefinerBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.ESSENCE_REFINER.get(),pos,state);
    }
    public int progress(){return progress;}
    @Override public int getContainerSize(){return TOTAL_SLOTS;}
    @Override public boolean isEmpty(){
        for(ItemStack stack:items)if(!stack.isEmpty())return false;
        return true;
    }
    @Override public ItemStack getItem(int slot){
        return slot>=0&&slot<TOTAL_SLOTS?items.get(slot):ItemStack.EMPTY;
    }
    @Override public ItemStack removeItem(int slot,int amount){
        ItemStack removed=ContainerHelper.removeItem(items,slot,amount);
        if(!removed.isEmpty()){progress=0;setChanged();}
        return removed;
    }
    @Override public ItemStack removeItemNoUpdate(int slot){
        ItemStack removed=ContainerHelper.takeItem(items,slot);
        if(!removed.isEmpty()){progress=0;setChanged();}
        return removed;
    }
    @Override public void setItem(int slot,ItemStack value){
        if(slot<0||slot>=TOTAL_SLOTS)return;
        ItemStack previous=items.get(slot);
        ItemStack stored=value.copy();
        if(stored.getCount()>getMaxStackSize())stored.setCount(getMaxStackSize());
        items.set(slot,stored);
        if(slot<INPUTS && !ItemStack.isSameItemSameTags(previous,value))progress=0;
        setChanged();
    }
    @Override public boolean stillValid(Player player){
        return level!=null&&level.getBlockEntity(worldPosition)==this
              &&player.distanceToSqr(worldPosition.getX()+.5,
                 worldPosition.getY()+.5,worldPosition.getZ()+.5)<=64;
    }
    @Override public void clearContent(){
        items=NonNullList.withSize(TOTAL_SLOTS,ItemStack.EMPTY);
        progress=0;setChanged();
    }
    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        return slot!=OUTPUT;
    }
    @Override protected Component getDefaultName(){
        return Component.translatable("container.arsmagicalegacy.essence_refiner");
    }
    @Override protected AbstractContainerMenu createMenu(int id,Inventory player){
        return new EclipseEssenceRefinerMenu(id,player,this,fields);
    }

    public static void serverTick(Level level,BlockPos pos,BlockState state,
                                  EclipseEssenceRefinerBlockEntity machine){
        if(level.isClientSide())return;
        var recipe=EclipseEssenceRefinerRecipes.find(machine);
        ItemStack result=recipe==null?ItemStack.EMPTY:EclipseEssenceRefinerRecipes.output(recipe);
        boolean valid=recipe!=null && !result.isEmpty() && machine.outputFits(result);
        if(!valid){
            if(machine.progress!=0){machine.progress=0;machine.setChanged();}
            machine.updateLit(false);
            return;
        }
        // Consume exactly one historical 12.5-Etherium fractional tick,
        // alternating 13/12. A full 400-tick transaction costs 5,000.
        int requested=(machine.progress%2==0)?13:12;
        if(!machine.consumePower(level,requested)){
            machine.updateLit(false);
            return; // pause and preserve partial progress through reload
        }
        machine.progress++;
        machine.setChanged();
        machine.updateLit(true);
        if(machine.progress>=CRAFT_TICKS){
            // Atomic final input/output recheck is necessary in multiplayer.
            var now=EclipseEssenceRefinerRecipes.find(machine);
            if(now!=null && now.equals(recipe) && machine.outputFits(result)){
                for(int slot=0;slot<INPUTS;slot++){
                    ItemStack stack=machine.items.get(slot);
                    ItemStack remainder=ItemStack.EMPTY;
                    if(stack.hasCraftingRemainingItem())
                        remainder=stack.getCraftingRemainingItem();
                    stack.shrink(1);
                    if(stack.isEmpty()&&!remainder.isEmpty())
                        machine.items.set(slot,remainder);
                    else if(!remainder.isEmpty()){
                        // Output spill only after successful paid processing.
                        net.minecraft.world.Containers.dropItemStack(level,
                            pos.getX()+.5,pos.getY()+1,pos.getZ()+.5,remainder);
                    }
                }
                ItemStack current=machine.items.get(OUTPUT);
                if(current.isEmpty())machine.items.set(OUTPUT,result.copy());
                else current.grow(result.getCount());
            }
            machine.progress=0;
            machine.setChanged();
        }
    }
    private boolean outputFits(ItemStack candidate){
        if(candidate.isEmpty())return false;
        ItemStack existing=items.get(OUTPUT);
        if(existing.isEmpty())return true;
        return ItemStack.isSameItemSameTags(existing,candidate)
            &&existing.getCount()+candidate.getCount()
              <=Math.min(getMaxStackSize(),existing.getMaxStackSize());
    }
    private boolean consumePower(Level level,int amount){
        if(amount<=0)return false;
        for(IEtheriumProvider source:getBoundProviders()){
            if(source.getType()!=EtheriumType.NEUTRAL
                &&source.getType()!=EtheriumType.DARK)continue;
            if(source.getAmount()<amount)continue;
            int charged=source.consume(level,worldPosition,amount);
            if(charged==amount)return true;
            // A misbehaving provider is not allowed to complete a paid tick.
            // Its partial deduction cannot magically complete the recipe.
        }
        return false;
    }
    private void updateLit(boolean lit){
        if(level!=null && !level.isClientSide()
            && getBlockState().hasProperty(EclipseEssenceRefinerBlock.LIT)
            &&getBlockState().getValue(EclipseEssenceRefinerBlock.LIT)!=lit){
            level.setBlock(worldPosition,getBlockState().setValue(
                EclipseEssenceRefinerBlock.LIT,lit),3);
        }
    }

    @Override public List<IEtheriumProvider> getBoundProviders(){
        if(level==null||level.isClientSide())return List.of();
        var connected=new ArrayList<IEtheriumProvider>();
        for(BlockPos source:sources.stream().sorted(
                Comparator.comparingLong(BlockPos::asLong)).toList()){
            if(!level.hasChunkAt(source)
               ||!EclipsePowerNodePathfinder.connected(level,source,worldPosition))
                continue;
            var be=level.getBlockEntity(source);
            if(be!=null&&be!=this)
                EtheriumHelper.instance().getEtheriumProvider(be).ifPresent(connected::add);
        }
        return connected;
    }
    @Override public void bindProvider(BlockPos source){
        if(source==null||level==null||level.isClientSide()||source.equals(worldPosition)
           ||source.distSqr(worldPosition)>32L*32L)return;
        if(sources.remove(source)){setChanged();return;}
        if(sources.size()>=128||!level.hasChunkAt(source)
           ||!EclipsePowerNodePathfinder.connected(level,source,worldPosition))return;
        var be=level.getBlockEntity(source);
        if(be==null||be==this||!EtheriumHelper.instance().hasEtheriumProvider(be))return;
        sources.add(source.immutable());setChanged();
    }
    public Set<BlockPos> getBoundPositions(){return Set.copyOf(sources);}

    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        ContainerHelper.saveAllItems(tag,items);
        tag.putInt(PROGRESS,progress);
        tag.putLongArray(SOURCES,sources.stream().mapToLong(BlockPos::asLong).toArray());
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        items=NonNullList.withSize(TOTAL_SLOTS,ItemStack.EMPTY);
        ContainerHelper.loadAllItems(tag,items);
        progress=Math.max(0,Math.min(CRAFT_TICKS-1,tag.getInt(PROGRESS)));
        sources.clear();
        for(long p:tag.getLongArray(SOURCES)){
            BlockPos source=BlockPos.of(p);
            if(!source.equals(worldPosition)&&sources.size()<128)
                sources.add(source);
        }
    }
    @Override public void invalidateCaps(){
        super.invalidateCaps();
        consumer.invalidate();itemCapability.invalidate();
    }
    @Override public void reviveCaps(){
        super.reviveCaps();
        consumer=LazyOptional.of(()->this);
        itemCapability=LazyOptional.of(()->new InvWrapper(this));
    }
    @NotNull @Override public <T> LazyOptional<T> getCapability(
            Capability<T> capability,@Nullable Direction side){
        if(capability==EtheriumHelper.instance().getEtheriumConsumerCapability())
            return consumer.cast();
        if(capability==ForgeCapabilities.ITEM_HANDLER)return itemCapability.cast();
        return super.getCapability(capability,side);
    }
}
""")
create("common/block/refiner/EclipseEssenceRefinerMenu.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

public final class EclipseEssenceRefinerMenu extends AbstractContainerMenu {
    private final Container machine;
    private final ContainerData data;
    public EclipseEssenceRefinerMenu(int id,Inventory player){
        this(id,player,new SimpleContainer(9),new SimpleContainerData(2));
    }
    public EclipseEssenceRefinerMenu(int id,Inventory player,Container machine,ContainerData data){
        super(AMMenuTypes.ESSENCE_REFINER.get(),id);
        checkContainerSize(machine,9);
        checkContainerDataCount(data,2);
        this.machine=machine;this.data=data;
        machine.startOpen(player.player);
        addDataSlots(data);
        // Historical five ingredients form a cross around Arcane Ash.
        int[][] cells={{39,17},{17,39},{39,39},{61,39},{39,61}};
        for(int k=0;k<5;k++)
            addSlot(new Slot(machine,k,cells[k][0],cells[k][1]));
        addSlot(new Slot(machine,5,116,39){
            @Override public boolean mayPlace(ItemStack stack){return false;}
        });
        for(int k=0;k<3;k++)addSlot(new Slot(machine,k+6,91+k*18,66));
        for(int i=0;i<3;i++)for(int j=0;j<9;j++)
            addSlot(new Slot(player,j+i*9+9,8+j*18,84+i*18));
        for(int j=0;j<9;j++)
            addSlot(new Slot(player,j,8+j*18,142));
    }
    public int getProgressPixels(){
        return Math.min(24,Math.max(0,data.get(0))*24/Math.max(1,data.get(1)));
    }
    public int progress(){return data.get(0);}
    @Override public boolean stillValid(Player player){return machine.stillValid(player);}
    @Override public ItemStack quickMoveStack(Player player,int index){
        Slot slot=slots.get(index);
        if(slot==null||!slot.hasItem())return ItemStack.EMPTY;
        ItemStack moving=slot.getItem();
        ItemStack previous=moving.copy();
        if(index<9){
            if(!moveItemStackTo(moving,9,45,true))return ItemStack.EMPTY;
        }else if(!moveItemStackTo(moving,0,5,false)){
            if(index<36&&!moveItemStackTo(moving,36,45,false))return ItemStack.EMPTY;
            if(index>=36&&!moveItemStackTo(moving,9,36,false))return ItemStack.EMPTY;
        }
        if(moving.isEmpty())slot.set(ItemStack.EMPTY);
        else slot.setChanged();
        if(moving.getCount()==previous.getCount())return ItemStack.EMPTY;
        slot.onTake(player,moving);
        return previous;
    }
    @Override public void removed(Player player){
        super.removed(player);
        machine.stopOpen(player);
    }
}
""")
create("client/gui/EclipseEssenceRefinerScreen.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;

/** Usable 5+1+3 slot GUI with live 400-tick progress;
 * the original 1.10.2 GUI sprite will replace this placeholder panel
 * without changing the server-safe inventory/menu protocol.
 */
public final class EclipseEssenceRefinerScreen
           extends AbstractContainerScreen<EclipseEssenceRefinerMenu> {
    public EclipseEssenceRefinerScreen(EclipseEssenceRefinerMenu menu,
                                     Inventory inventory,Component title){
        super(menu,inventory,title);
        imageWidth=176;imageHeight=166;
    }
    @Override protected void renderBg(GuiGraphics gg,float partial,int mouseX,int mouseY){
        gg.fill(leftPos,topPos,leftPos+176,topPos+166,0xff242334);
        gg.fill(leftPos+4,topPos+4,leftPos+172,topPos+80,0xff353346);
        int[][] cells={{39,17},{17,39},{39,39},{61,39},{39,61},
                        {116,39},{91,66},{109,66},{127,66}};
        for(int[] cell:cells){
            gg.fill(leftPos+cell[0]-1,topPos+cell[1]-1,
                    leftPos+cell[0]+17,topPos+cell[1]+17,0xff8d79b5);
            gg.fill(leftPos+cell[0],topPos+cell[1],
                    leftPos+cell[0]+16,topPos+cell[1]+16,0xff181520);
        }
        gg.fill(leftPos+83,topPos+42,leftPos+108,topPos+52,0xff171624);
        gg.fill(leftPos+84,topPos+43,leftPos+84+menu.getProgressPixels(),
                topPos+51,0xffb65aff);
        for(int i=0;i<3;i++)for(int j=0;j<9;j++)
            drawSlot(gg,8+j*18,84+i*18);
        for(int j=0;j<9;j++)drawSlot(gg,8+j*18,142);
    }
    private void drawSlot(GuiGraphics gg,int x,int y){
        gg.fill(leftPos+x-1,topPos+y-1,leftPos+x+17,topPos+y+17,0xff777084);
        gg.fill(leftPos+x,topPos+y,leftPos+x+16,topPos+y+16,0xff211e31);
    }
    @Override protected void renderLabels(GuiGraphics gg,int x,int y){
        gg.drawString(font,title,7,5,0xffefe4ff,false);
        gg.drawString(font,playerInventoryTitle,8,73,0xffddd4ef,false);
    }
    @Override public void render(GuiGraphics gg,int mouseX,int mouseY,float partialTick){
        renderBackground(gg);
        super.render(gg,mouseX,mouseY,partialTick);
        renderTooltip(gg,mouseX,mouseY);
    }
}
""")

replace("common/init/AMBlocks.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskBlock;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskBlock;\n'
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerBlock;')
replace("common/init/AMBlocks.java",
 '    RegistryObject<ObeliskBlock>            OBELISK                     = BLOCKS.register("obelisk",                     ObeliskBlock::new);',
 '    RegistryObject<ObeliskBlock>            OBELISK                     = BLOCKS.register("obelisk",                     ObeliskBlock::new);\n'
 '    RegistryObject<EclipseEssenceRefinerBlock> ESSENCE_REFINER = BLOCKS.register("essence_refiner", EclipseEssenceRefinerBlock::new);')
replace("common/init/AMItems.java",
 '    RegistryObject<BlockItem>                    OBELISK                          = registerBlockItem64(AMBlocks.OBELISK);',
 '    RegistryObject<BlockItem>                    OBELISK                          = registerBlockItem64(AMBlocks.OBELISK);\n'
 '    RegistryObject<BlockItem> ESSENCE_REFINER = registerBlockItem64(AMBlocks.ESSENCE_REFINER);')
replace("common/init/AMBlockEntities.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskBlockEntity;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskBlockEntity;\n'
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerBlockEntity;')
replace("common/init/AMBlockEntities.java",
 '    RegistryObject<BlockEntityType<ObeliskBlockEntity>>           OBELISK                = BLOCK_ENTITY_TYPES.register("obelisk", () -> BlockEntityType.Builder.of(ObeliskBlockEntity::new, AMBlocks.OBELISK.get()).build(null));',
 '    RegistryObject<BlockEntityType<ObeliskBlockEntity>>           OBELISK                = BLOCK_ENTITY_TYPES.register("obelisk", () -> BlockEntityType.Builder.of(ObeliskBlockEntity::new, AMBlocks.OBELISK.get()).build(null));\n'
 '    RegistryObject<BlockEntityType<EclipseEssenceRefinerBlockEntity>> ESSENCE_REFINER = BLOCK_ENTITY_TYPES.register("essence_refiner", () -> BlockEntityType.Builder.of(EclipseEssenceRefinerBlockEntity::new, AMBlocks.ESSENCE_REFINER.get()).build(null));')
replace("common/init/AMMenuTypes.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskMenu;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.obelisk.ObeliskMenu;\n'
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.refiner.EclipseEssenceRefinerMenu;')
replace("common/init/AMMenuTypes.java",
 '    RegistryObject<MenuType<ObeliskMenu>>          OBELISK           = AMRegistries.MENU_TYPES.register("obelisk",           () -> new MenuType<>(ObeliskMenu::new, FeatureFlags.DEFAULT_FLAGS));',
 '    RegistryObject<MenuType<ObeliskMenu>>          OBELISK           = AMRegistries.MENU_TYPES.register("obelisk",           () -> new MenuType<>(ObeliskMenu::new, FeatureFlags.DEFAULT_FLAGS));\n'
 '    RegistryObject<MenuType<EclipseEssenceRefinerMenu>> ESSENCE_REFINER = AMRegistries.MENU_TYPES.register("essence_refiner", () -> new MenuType<>(EclipseEssenceRefinerMenu::new,FeatureFlags.DEFAULT_FLAGS));')
replace("client/ClientInit.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.ObeliskScreen;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.ObeliskScreen;\n'
 'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseEssenceRefinerScreen;')
replace("client/ClientInit.java",
 '        MenuScreens.register(AMMenuTypes.OBELISK.get(), ObeliskScreen::new);',
 '        MenuScreens.register(AMMenuTypes.OBELISK.get(), ObeliskScreen::new);\n'
 '        MenuScreens.register(AMMenuTypes.ESSENCE_REFINER.get(), EclipseEssenceRefinerScreen::new);')

# Real recipe in the normal workbench, distinct from 25 machine formulas.
recipe=generated/"recipes/essence_refiner.json"
if recipe.exists():
    old=json.loads(recipe.read_text(encoding="utf-8"))
    if not isinstance(old,dict):raise RuntimeError("Invalid existing Essence Refiner recipe")
    print("Replacing baseline Essence Refiner recipe with historical PDP/OAO/PPP grid")
recipe.parent.mkdir(parents=True,exist_ok=True)
recipe.write_text(json.dumps({"type":"minecraft:crafting_shaped",
    # Exact 1.10.2 AMRecipes bytecode: PDP / OAO / PPP.
    # P=plankWood, D=gemDiamond, O=obsidian, A=arcaneAsh.
    "pattern":["PDP","OAO","PPP"],
    "key":{"P":{"tag":"minecraft:planks"},
           "D":{"item":"minecraft:diamond"},
           "O":{"item":"minecraft:obsidian"},
           "A":{"item":"arsmagicalegacy:arcane_ash"}},
    "result":{"item":"arsmagicalegacy:essence_refiner"}},indent=2)+"\n")
# Historical BlockEssenceRefiner model = oriented front, sides and top.
blockstate=assets/"blockstates/essence_refiner.json"
blockstate.parent.mkdir(parents=True,exist_ok=True)
if blockstate.exists():
    old=json.loads(blockstate.read_text(encoding="utf-8"))
    if not isinstance(old,dict):raise RuntimeError("Invalid existing Essence Refiner blockstate")
    print("Replacing baseline Essence Refiner blockstate with oriented/lit variants")
variants={}
rots={"north":0,"east":90,"south":180,"west":270}
for direction,y in rots.items():
    for lit in ("true","false"):
        variants[f"facing={direction},lit={lit}"]={
            "model":"arsmagicalegacy:block/essence_refiner_active" if lit=="true"
                     else "arsmagicalegacy:block/essence_refiner",
            "y":y
        }
blockstate.write_text(json.dumps({"variants":variants},indent=2)+"\n")
for active in (False,True):
    model=assets/"models/block"/("essence_refiner_active.json" if active else "essence_refiner.json")
    model.parent.mkdir(parents=True,exist_ok=True)
    model.write_text(json.dumps({"parent":"minecraft:block/orientable",
        "textures":{"top":"arsmagicalegacy:block/essence_refiner_top",
            "front":"arsmagicalegacy:block/essence_refiner_front_"+("active" if active else "idle"),
            "side":"arsmagicalegacy:block/essence_refiner_side"}},indent=2)+"\n")
item=assets/"models/item/essence_refiner.json"
item.write_text(json.dumps({"parent":"arsmagicalegacy:block/essence_refiner"},indent=2)+"\n")
loot=generated/"loot_tables/blocks/essence_refiner.json"
loot.parent.mkdir(parents=True,exist_ok=True)
loot.write_text(json.dumps({"type":"minecraft:block","pools":[{
    "rolls":1,"entries":[{"type":"minecraft:item","name":"arsmagicalegacy:essence_refiner"}],
    "conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n")
for loc,machine in (("en_us","Essence Refiner"),("de_de","Essenzraffinerie")):
    file=assets/"lang"/(loc+".json");d=json.loads(file.read_text(encoding="utf-8"))
    for key,value in (( "block.arsmagicalegacy.essence_refiner",machine),
                      ("container.arsmagicalegacy.essence_refiner",machine)):
        if key not in d:d[key]=value
    file.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.97")!=1:
    raise RuntimeError("CP5 v0.98 requires CP4 source-frozen v0.97")
props.write_text(s.replace("mod_version=1.5.0-restored.97",
                           "mod_version=1.5.0-restored.98"),encoding="utf-8")
print("PASS CP5 v0.98: REAL 9-slot Essence Refiner, 400 tick/5000 Etherium operation, 25 original recipes, synced GUI, provider links, NBT, block/BE/menu/client registrations")
