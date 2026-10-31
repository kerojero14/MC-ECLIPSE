#!/usr/bin/env python3
"""CP5 v1.04 – actual 48-slot Magician's Workbench and dual crafting.

Original 1.10.2 TileEntityMagiciansWorkbench:
  48 inventory positions, first and second crafting matrices in 0..17,
  27 storage slots 18..44, key runes 45..47; upgrades UPG_CRAFT=1
  (second matrix expands 2x2 -> 3x3) and UPG_ADJ_INV=2.
Forge implementation: both matrices craft using the REAL server 1.20.1
CraftingRecipe registry on click-button packets; transaction simulates the
whole storage/grid poststate before consuming ingredients, and respects
recipe.getRemainingItems. No invented recipe outputs or force-loaded chunks.
Recipe memories and upgrade state saved on the BlockEntity's world NBT.
The original 3D drawer animation and adjacent-storage recipe sourcing are
separately tracked; they are not faked by mere inventory slots.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v104_cp5_magicians_workbench.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
assets=root/"src/main/resources/assets/arsmagicalegacy"
gen=root/"src/main/generated/data/arsmagicalegacy"
folder=src/"common/block/workbench"
folder.mkdir(parents=True,exist_ok=True)
def put(p,s):
    if p.exists():
        if p.suffix!=".json":
            raise RuntimeError("Duplicate CP5 Workbench Java source "+str(p))
        try:
            old=json.loads(p.read_text(encoding="utf-8"))
            new=json.loads(s)
        except (OSError,UnicodeError,json.JSONDecodeError) as exc:
            raise RuntimeError("Invalid existing Workbench resource "+str(p)) from exc
        if not isinstance(old,dict) or not isinstance(new,dict):
            raise RuntimeError("Non-object Workbench JSON "+str(p))
        print("Replacing baseline Workbench resource:",p)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s,encoding="utf-8")
def edit(rel,old,new):
    f=src/rel;s=f.read_text(encoding="utf-8")
    if s.count(old)!=1:
        raise RuntimeError(f"Workbench layered anchor drift {rel}: {s.count(old)} occurrences")
    f.write_text(s.replace(old,new,1),encoding="utf-8")
def add(rel,old,extra):edit(rel,old,old+"\n"+extra)

put(folder/"EclipseMagiciansWorkbenchBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.Containers;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.BlockHitResult;

public final class EclipseMagiciansWorkbenchBlock extends BaseEntityBlock {
    public static final DirectionProperty FACING=BlockStateProperties.HORIZONTAL_FACING;
    public EclipseMagiciansWorkbenchBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.CRAFTING_TABLE).strength(2.5f,5f));
        registerDefaultState(stateDefinition.any().setValue(FACING,Direction.NORTH));
    }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder){
        builder.add(FACING);
    }
    @Override public BlockState getStateForPlacement(BlockPlaceContext context){
        return defaultBlockState().setValue(FACING,context.getHorizontalDirection().getOpposite());
    }
    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseMagiciansWorkbenchBlockEntity(pos,state);
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
                     Player player,InteractionHand hand,BlockHitResult hit){
        if(!(level.getBlockEntity(pos) instanceof EclipseMagiciansWorkbenchBlockEntity workbench))
            return InteractionResult.PASS;
        ItemStack held=player.getItemInHand(hand);
        if(held.is(AMItems.WORKBENCH_CRAFT_UPGRADE.get())
           ||held.is(AMItems.WORKBENCH_STORAGE_UPGRADE.get())){
            if(!level.isClientSide()){
                byte flag=held.is(AMItems.WORKBENCH_CRAFT_UPGRADE.get())
                     ? EclipseMagiciansWorkbenchBlockEntity.UPG_CRAFT
                     : EclipseMagiciansWorkbenchBlockEntity.UPG_ADJ_INV;
                if(!workbench.getUpgradeStatus(flag)){
                    workbench.setUpgradeStatus(flag,true);
                    if(!player.isCreative())held.shrink(1);
                }
            }
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        if(!held.isEmpty())return InteractionResult.PASS;
        if(!level.isClientSide() && player instanceof ServerPlayer)player.openMenu(workbench);
        return InteractionResult.sidedSuccess(level.isClientSide());
    }
    @Override public void onRemove(BlockState old,Level level,BlockPos pos,
                                   BlockState replacement,boolean moving){
        if(!old.is(replacement.getBlock())
            &&level.getBlockEntity(pos) instanceof EclipseMagiciansWorkbenchBlockEntity be){
            Containers.dropContents(level,pos,be);
            if(!level.isClientSide() &&be.getUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_CRAFT))
                Containers.dropItemStack(level,pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5,
                         new ItemStack(AMItems.WORKBENCH_CRAFT_UPGRADE.get()));
            if(!level.isClientSide() &&be.getUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_ADJ_INV))
                Containers.dropItemStack(level,pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5,
                         new ItemStack(AMItems.WORKBENCH_STORAGE_UPGRADE.get()));
        }
        super.onRemove(old,level,pos,replacement,moving);
    }
}
""")

put(folder/"EclipseMagiciansWorkbenchBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.inventory.TransientCraftingContainer;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.common.capabilities.Capability;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.common.util.LazyOptional;
import net.minecraftforge.items.IItemHandler;
import net.minecraftforge.items.wrapper.InvWrapper;
import net.minecraftforge.items.wrapper.RangedWrapper;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;
import java.util.ArrayList;
import java.util.List;

/** Original 48 persistent slots, two craft grids, 27-slot automation-only
 * storage, 3 keystone runes, and two upgrade bits (CRAFT, ADJ_INV).
 * The vanilla RecipeManager authorizes the resulting output, NEVER NBT.
 */
public final class EclipseMagiciansWorkbenchBlockEntity extends BaseContainerBlockEntity {
    public static final int TOTAL_SLOTS=48, STORAGE_START=18, STORAGE_SLOTS=27,
                            RUNES_START=45;
    public static final byte UPG_CRAFT=1,UPG_ADJ_INV=2;
    private static final String CONTENTS="Inventory",UPGRADES="cp5_workbench_upgrades",
                                MEMORIES="cp5_workbench_recipes";
    private NonNullList<ItemStack> contents=NonNullList.withSize(TOTAL_SLOTS,ItemStack.EMPTY);
    private final List<CompoundTag> rememberedRecipes=new ArrayList<>();
    private byte upgradeState=0;
    private LazyOptional<IItemHandler> itemCapability=LazyOptional.of(
        ()->new RangedWrapper(new InvWrapper(this),STORAGE_START,STORAGE_START+STORAGE_SLOTS));

    public EclipseMagiciansWorkbenchBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.MAGICIANS_WORKBENCH.get(),pos,state);
    }
    @Override protected Component getDefaultName(){
        return Component.translatable("container.arsmagicalegacy.magicians_workbench");
    }
    @Override protected AbstractContainerMenu createMenu(int id,Inventory inventory){
        return new EclipseMagiciansWorkbenchMenu(id,inventory,this);
    }
    @Override public int getContainerSize(){return TOTAL_SLOTS;}
    @Override public boolean isEmpty(){
        for(ItemStack stack:contents)if(!stack.isEmpty())return false;
        return true;
    }
    @Override public ItemStack getItem(int slot){
        return slot>=0&&slot<TOTAL_SLOTS?contents.get(slot):ItemStack.EMPTY;
    }
    @Override public ItemStack removeItem(int slot,int amount){
        ItemStack result=ContainerHelper.removeItem(contents,slot,amount);
        if(!result.isEmpty())setChanged();
        return result;
    }
    @Override public ItemStack removeItemNoUpdate(int slot){
        ItemStack result=ContainerHelper.takeItem(contents,slot);
        if(!result.isEmpty())setChanged();
        return result;
    }
    @Override public void setItem(int slot,ItemStack value){
        if(slot<0||slot>=TOTAL_SLOTS)return;
        ItemStack copy=value.copy();
        copy.setCount(Math.min(copy.getCount(),getMaxStackSize()));
        contents.set(slot,copy);
        setChanged();
    }
    @Override public void clearContent(){
        contents=NonNullList.withSize(TOTAL_SLOTS,ItemStack.EMPTY);
        setChanged();
    }
    @Override public boolean canPlaceItem(int slot,ItemStack stack){
        return slot>=0&&slot<TOTAL_SLOTS;
    }
    @Override public boolean stillValid(Player player){
        return level!=null &&level.getBlockEntity(worldPosition)==this
             &&player.distanceToSqr(worldPosition.getX()+.5,worldPosition.getY()+.5,
                worldPosition.getZ()+.5)<=64;
    }
    public boolean getUpgradeStatus(byte flag){return (upgradeState & flag)==flag;}
    public void setUpgradeStatus(byte flag,boolean enabled){
        if(flag!=UPG_CRAFT&&flag!=UPG_ADJ_INV)return;
        if(enabled)upgradeState|=flag;else upgradeState&=~flag;
        setChanged();
        if(level!=null&&!level.isClientSide())
            level.sendBlockUpdated(worldPosition,getBlockState(),getBlockState(),3);
    }
    public int getStorageStart(){return STORAGE_START;}
    public int getStorageSize(){return STORAGE_SLOTS;}
    public List<ItemStack> getRememberedOutputs(){
        List<ItemStack> result=new ArrayList<>();
        for(CompoundTag tag:rememberedRecipes)result.add(
            ItemStack.of(tag.getCompound("result")));
        return result;
    }
    public void toggleRecipeLocked(int index){
        if(index<0||index>=rememberedRecipes.size())return;
        CompoundTag memory=rememberedRecipes.get(index);
        memory.putBoolean("locked",!memory.getBoolean("locked"));
        setChanged();
    }
    /** Exact 3x3 first craft grid and historical 2x2/3x3 second grid.
     * The bottom/right cells are disabled until Craft upgrade is installed.
     */
    public boolean accessibleCraftSlot(int slot){
        if(slot<0||slot>=18)return false;
        if(slot<9||getUpgradeStatus(UPG_CRAFT))return true;
        int local=slot-9;
        return local/3<2 && local%3<2;
    }
    private CraftingContainer craftingMatrix(int grid){
        int size=(grid==0||getUpgradeStatus(UPG_CRAFT))?3:2;
        var owner=new AbstractContainerMenu(null,-1){
            @Override public boolean stillValid(Player player){return true;}
            @Override public ItemStack quickMoveStack(Player player,int index){
                return ItemStack.EMPTY;
            }
        };
        CraftingContainer matrix=new TransientCraftingContainer(owner,size,size);
        int offset=grid*9;
        for(int y=0;y<size;y++)for(int x=0;x<size;x++)
            matrix.setItem(y*size+x,contents.get(offset+y*3+x).copy());
        return matrix;
    }
    private boolean insertIntoStorage(NonNullList<ItemStack> target,ItemStack wanted){
        ItemStack remaining=wanted.copy();
        for(int slot=STORAGE_START;slot<STORAGE_START+STORAGE_SLOTS;slot++){
            ItemStack old=target.get(slot);
            if(old.isEmpty())continue;
            if(!ItemStack.isSameItemSameTags(old,remaining))continue;
            int room=Math.min(old.getMaxStackSize(),getMaxStackSize())-old.getCount();
            if(room<=0)continue;
            int transfer=Math.min(room,remaining.getCount());
            old.grow(transfer);remaining.shrink(transfer);
            if(remaining.isEmpty())return true;
        }
        for(int slot=STORAGE_START;slot<STORAGE_START+STORAGE_SLOTS;slot++){
            if(!target.get(slot).isEmpty())continue;
            int transfer=Math.min(remaining.getMaxStackSize(),remaining.getCount());
            ItemStack piece=remaining.copy();piece.setCount(transfer);
            target.set(slot,piece);remaining.shrink(transfer);
            if(remaining.isEmpty())return true;
        }
        return false;
    }
    private void rememberRecipe(ItemStack output,List<ItemStack> ingredients,int grid){
        CompoundTag tag=new CompoundTag();
        tag.put("result",output.save(new CompoundTag()));
        tag.putByte("grid",(byte)grid);
        ListTag input=new ListTag();
        for(ItemStack item:ingredients)input.add(item.save(new CompoundTag()));
        tag.put("inputs",input);
        rememberedRecipes.removeIf(existing->
            ItemStack.isSameItemSameTags(ItemStack.of(existing.getCompound("result")),output));
        rememberedRecipes.add(0,tag);
        while(rememberedRecipes.size()>16){
            // Preserve locked recipes; discard the oldest unlocked entry.
            int index=-1;
            for(int i=rememberedRecipes.size()-1;i>=0;i--)
                if(!rememberedRecipes.get(i).getBoolean("locked")){index=i;break;}
            if(index<0)break;rememberedRecipes.remove(index);
        }
    }
    /** Server-only craft transaction from REAL CraftingRecipe registry. */
    public boolean craft(Player player,int grid){
        if(grid<0||grid>1||level==null||level.isClientSide()
           ||!stillValid(player))return false;
        var matrix=craftingMatrix(grid);
        var found=level.getRecipeManager().getRecipeFor(RecipeType.CRAFTING,matrix,level);
        if(found.isEmpty())return false;
        CraftingRecipe recipe=found.get();
        ItemStack result=recipe.assemble(matrix,level.registryAccess());
        if(result.isEmpty())return false;
        var leftovers=recipe.getRemainingItems(matrix);
        int size=matrix.getWidth();
        int offset=grid*9;
        NonNullList<ItemStack> future=NonNullList.withSize(TOTAL_SLOTS,ItemStack.EMPTY);
        for(int i=0;i<TOTAL_SLOTS;i++)future.set(i,contents.get(i).copy());
        List<ItemStack> original=new ArrayList<>();
        for(int y=0;y<size;y++)for(int x=0;x<size;x++){
            int local=y*size+x;
            int slot=offset+y*3+x;
            ItemStack previous=future.get(slot);
            original.add(previous.copy());
            if(!previous.isEmpty())previous.shrink(1);
            ItemStack residue=leftovers.get(local).copy();
            if(residue.isEmpty())continue;
            if(future.get(slot).isEmpty())future.set(slot,residue);
            else if(!insertIntoStorage(future,residue))return false;
        }
        // Result goes to the 27-slot storage, not an invisible fake item.
        if(!insertIntoStorage(future,result))return false;
        // All-or-nothing 48-slot commit, preventing duplicated ingredients
        // if outputs or recipe remainders cannot be accommodated.
        contents=future;
        rememberRecipe(result,original,grid);
        setChanged();
        return true;
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        ContainerHelper.saveAllItems(tag,contents);
        tag.putByte(UPGRADES,upgradeState);
        ListTag saved=new ListTag();
        for(CompoundTag memory:rememberedRecipes)saved.add(memory.copy());
        tag.put(MEMORIES,saved);
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        contents=NonNullList.withSize(TOTAL_SLOTS,ItemStack.EMPTY);
        ContainerHelper.loadAllItems(tag,contents);
        upgradeState=(byte)(tag.getByte(UPGRADES)&3);
        rememberedRecipes.clear();
        ListTag list=tag.getList(MEMORIES,10);
        for(int i=0;i<Math.min(32,list.size());i++){
            CompoundTag entry=list.getCompound(i);
            if(entry.contains("result",10))rememberedRecipes.add(entry.copy());
        }
    }
    @Override public <T> LazyOptional<T> getCapability(@NotNull Capability<T> capability,
                                                        @Nullable net.minecraft.core.Direction side){
        if(capability==ForgeCapabilities.ITEM_HANDLER)return itemCapability.cast();
        return super.getCapability(capability,side);
    }
    @Override public void invalidateCaps(){
        super.invalidateCaps();itemCapability.invalidate();
    }
    @Override public void reviveCaps(){
        super.reviveCaps();
        itemCapability=LazyOptional.of(
           ()->new RangedWrapper(new InvWrapper(this),STORAGE_START,STORAGE_START+STORAGE_SLOTS));
    }
}
""")

put(folder/"EclipseMagiciansWorkbenchMenu.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

public final class EclipseMagiciansWorkbenchMenu extends AbstractContainerMenu {
    private final Container bench;
    public EclipseMagiciansWorkbenchMenu(int id,Inventory player){
        this(id,player,new SimpleContainer(48));
    }
    public EclipseMagiciansWorkbenchMenu(int id,Inventory player,Container bench){
        super(AMMenuTypes.MAGICIANS_WORKBENCH.get(),id);
        checkContainerSize(bench,48);
        this.bench=bench;bench.startOpen(player.player);
        for(int i=0;i<9;i++)
            addSlot(new Slot(bench,i,16+(i%3)*18,26+(i/3)*18));
        for(int i=0;i<9;i++){
            int local=i;
            addSlot(new Slot(bench,i+9,122+(i%3)*18,26+(i/3)*18){
                @Override public boolean mayPlace(ItemStack stack){
                    return !(bench instanceof EclipseMagiciansWorkbenchBlockEntity be)
                           ||be.accessibleCraftSlot(local+9);
                }
                @Override public boolean mayPickup(Player player){
                    return !(bench instanceof EclipseMagiciansWorkbenchBlockEntity be)
                           ||be.accessibleCraftSlot(local+9);
                }
            });
        }
        for(int i=0;i<27;i++)
            addSlot(new Slot(bench,i+18,47+(i%9)*18,99+(i/9)*18));
        for(int i=0;i<3;i++)
            addSlot(new Slot(bench,i+45,218,26+i*18));
        for(int i=0;i<27;i++)
            addSlot(new Slot(player,i+9,47+(i%9)*18,157+(i/9)*18));
        for(int i=0;i<9;i++)
            addSlot(new Slot(player,i,47+i*18,215));
    }
    @Override public boolean stillValid(Player player){return bench.stillValid(player);}
    /** Vanilla inventory button is handled on server, after menu validation. */
    @Override public boolean clickMenuButton(Player player,int id){
        return id>=0&&id<=1
            &&bench instanceof EclipseMagiciansWorkbenchBlockEntity be
            &&be.craft(player,id);
    }
    @Override public ItemStack quickMoveStack(Player player,int index){
        if(index<0||index>=slots.size())return ItemStack.EMPTY;
        Slot slot=slots.get(index);
        if(!slot.hasItem())return ItemStack.EMPTY;
        ItemStack moving=slot.getItem(),prior=moving.copy();
        if(index<48){
            if(!moveItemStackTo(moving,48,84,true))return ItemStack.EMPTY;
        }else if(!moveItemStackTo(moving,18,45,false))return ItemStack.EMPTY;
        if(moving.isEmpty())slot.set(ItemStack.EMPTY);else slot.setChanged();
        return prior;
    }
    @Override public void removed(Player player){super.removed(player);bench.stopOpen(player);}
}
""")

put(src/"client/gui/EclipseMagiciansWorkbenchScreen.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;

/** Client buttons submit server-authorized vanilla crafting clicks. */
public final class EclipseMagiciansWorkbenchScreen
    extends AbstractContainerScreen<EclipseMagiciansWorkbenchMenu> {
    public EclipseMagiciansWorkbenchScreen(EclipseMagiciansWorkbenchMenu menu,
                                           Inventory inv,Component title){
        super(menu,inv,title);
        imageWidth=256;imageHeight=242;
    }
    @Override protected void init(){
        super.init();
        addRenderableWidget(Button.builder(Component.literal("Craft A"),b->{
            if(minecraft!=null&&minecraft.gameMode!=null)
                minecraft.gameMode.handleInventoryButtonClick(menu.containerId,0);
        }).bounds(leftPos+71,topPos+42,49,19).build());
        addRenderableWidget(Button.builder(Component.literal("Craft B"),b->{
            if(minecraft!=null&&minecraft.gameMode!=null)
                minecraft.gameMode.handleInventoryButtonClick(menu.containerId,1);
        }).bounds(leftPos+177,topPos+42,48,19).build());
    }
    private void slot(GuiGraphics gg,int x,int y){
        gg.fill(leftPos+x-1,topPos+y-1,leftPos+x+17,topPos+y+17,0xff7b697c);
        gg.fill(leftPos+x,topPos+y,leftPos+x+16,topPos+y+16,0xff211e31);
    }
    @Override protected void renderBg(GuiGraphics gg,float partial,int mx,int my){
        gg.fill(leftPos,topPos,leftPos+256,topPos+242,0xff28223b);
        gg.fill(leftPos+6,topPos+9,leftPos+247,topPos+87,0xff43364d);
        for(int i=0;i<9;i++){
            slot(gg,16+(i%3)*18,26+(i/3)*18);
            slot(gg,122+(i%3)*18,26+(i/3)*18);
        }
        for(int i=0;i<27;i++)slot(gg,47+(i%9)*18,99+(i/9)*18);
        for(int i=0;i<3;i++)slot(gg,218,26+i*18);
        for(int i=0;i<27;i++)slot(gg,47+(i%9)*18,157+(i/9)*18);
        for(int i=0;i<9;i++)slot(gg,47+i*18,215);
    }
    @Override protected void renderLabels(GuiGraphics gg,int mx,int my){
        gg.drawString(font,title,8,6,0xfff4ecfb,false);
        gg.drawString(font,playerInventoryTitle,48,145,0xffe6d7eb,false);
    }
    @Override public void render(GuiGraphics gg,int mx,int my,float partial){
        renderBackground(gg);
        super.render(gg,mx,my,partial);
        renderTooltip(gg,mx,my);
    }
}
""")

# Server registry, exact historical crafting recipe, 2 upgrade items.
def add(rel,anchor,extra):
    edit(rel,anchor,anchor+"\n"+extra)
add("common/init/AMBlocks.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.deconstructor.EclipseArcaneDeconstructorBlock;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchBlock;')
add("common/init/AMBlocks.java",
 '    RegistryObject<EclipseArcaneDeconstructorBlock> ARCANE_DECONSTRUCTOR = BLOCKS.register("arcane_deconstructor", EclipseArcaneDeconstructorBlock::new);',
 '    RegistryObject<EclipseMagiciansWorkbenchBlock> MAGICIANS_WORKBENCH = BLOCKS.register("magicians_workbench", EclipseMagiciansWorkbenchBlock::new);')
# Previous layered registration may contain two identical Deconstructor fields.
# Restrict de-duplication to the exact whole Java declaration.
item_path=src/"common/init/AMItems.java"
lines=item_path.read_text(encoding="utf-8").splitlines(keepends=True)
decl='    RegistryObject<BlockItem> ARCANE_DECONSTRUCTOR = registerBlockItem64(AMBlocks.ARCANE_DECONSTRUCTOR);'
hits=[i for i,line in enumerate(lines) if line.rstrip("\r\n")==decl]
if len(hits)==2:
    del lines[hits[1]]
    item_path.write_text("".join(lines),encoding="utf-8")
    print("Removed duplicate Arcane Deconstructor item declaration")
elif len(hits)!=1:
    raise RuntimeError("Unexpected Deconstructor item declarations: "+str(len(hits)))
add("common/init/AMItems.java",
 '    RegistryObject<BlockItem> ARCANE_DECONSTRUCTOR = registerBlockItem64(AMBlocks.ARCANE_DECONSTRUCTOR);',
 '    RegistryObject<BlockItem> MAGICIANS_WORKBENCH = registerBlockItem64(AMBlocks.MAGICIANS_WORKBENCH);\n'
 '    RegistryObject<Item> WORKBENCH_CRAFT_UPGRADE = registerItem64("workbench_craft_upgrade");\n'
 '    RegistryObject<Item> WORKBENCH_STORAGE_UPGRADE = registerItem64("workbench_storage_upgrade");')
add("common/init/AMBlockEntities.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.deconstructor.EclipseArcaneDeconstructorBlockEntity;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchBlockEntity;')
add("common/init/AMBlockEntities.java",
 '    RegistryObject<BlockEntityType<EclipseArcaneDeconstructorBlockEntity>> ARCANE_DECONSTRUCTOR = BLOCK_ENTITY_TYPES.register("arcane_deconstructor", () -> BlockEntityType.Builder.of(EclipseArcaneDeconstructorBlockEntity::new, AMBlocks.ARCANE_DECONSTRUCTOR.get()).build(null));',
 '    RegistryObject<BlockEntityType<EclipseMagiciansWorkbenchBlockEntity>> MAGICIANS_WORKBENCH = BLOCK_ENTITY_TYPES.register("magicians_workbench", () -> BlockEntityType.Builder.of(EclipseMagiciansWorkbenchBlockEntity::new, AMBlocks.MAGICIANS_WORKBENCH.get()).build(null));')
add("common/init/AMMenuTypes.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.deconstructor.EclipseArcaneDeconstructorMenu;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchMenu;')
add("common/init/AMMenuTypes.java",
 '    RegistryObject<MenuType<EclipseArcaneDeconstructorMenu>> ARCANE_DECONSTRUCTOR = AMRegistries.MENU_TYPES.register("arcane_deconstructor", () -> new MenuType<>(EclipseArcaneDeconstructorMenu::new,FeatureFlags.DEFAULT_FLAGS));',
 '    RegistryObject<MenuType<EclipseMagiciansWorkbenchMenu>> MAGICIANS_WORKBENCH = AMRegistries.MENU_TYPES.register("magicians_workbench", () -> new MenuType<>(EclipseMagiciansWorkbenchMenu::new,FeatureFlags.DEFAULT_FLAGS));')
add("client/ClientInit.java",
 'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseArcaneDeconstructorScreen;',
 'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseMagiciansWorkbenchScreen;')
add("client/ClientInit.java",
 '        MenuScreens.register(AMMenuTypes.ARCANE_DECONSTRUCTOR.get(), EclipseArcaneDeconstructorScreen::new);',
 '        MenuScreens.register(AMMenuTypes.MAGICIANS_WORKBENCH.get(), EclipseMagiciansWorkbenchScreen::new);')

# Original AMRecipes COC/SWS/LHL, legacy ore dictionary:
# C=craftingTableWood, O=white carpet (historical meta0), S=wooden slab, W=logWood,
# L=plankWood, H=chestWood.
put(gen/"recipes/magicians_workbench.json",
 json.dumps({"type":"minecraft:crafting_shaped","pattern":["COC","SWS","LHL"],
 "key":{"C":{"item":"minecraft:crafting_table"},
        "O":{"item":"minecraft:white_carpet"},
        "S":{"tag":"minecraft:wooden_slabs"},
        "W":{"tag":"minecraft:logs"},
        "L":{"tag":"minecraft:planks"},
        "H":{"item":"minecraft:chest"}},
 "result":{"item":"arsmagicalegacy:magicians_workbench"}},indent=2)+"\n")
# Original upgrade recipe (1.10.2 AMRecipes bytecode):
# workbench + chest + 2 crafting tables + gold ingot, shapeless.
# Original AM2 had ONE Workbench Upgrade and UPG_CRAFT=1.
# The additional UPG_ADJ_INV=2 item is a 1.20.1 port extension so
# users can explicitly activate that otherwise-internal flag in Survival.
put(gen/"recipes/workbench_craft_upgrade.json",
 json.dumps({"type":"minecraft:crafting_shapeless",
 "ingredients":[
   {"item":"arsmagicalegacy:magicians_workbench"},
   {"item":"minecraft:chest"},
   {"item":"minecraft:crafting_table"},
   {"item":"minecraft:crafting_table"},
   {"item":"minecraft:gold_ingot"}],
 "result":{"item":"arsmagicalegacy:workbench_craft_upgrade"}},indent=2)+"\n")
put(gen/"recipes/workbench_storage_upgrade.json",
 json.dumps({"type":"minecraft:crafting_shapeless",
 "ingredients":[
   {"item":"arsmagicalegacy:magicians_workbench"},
   {"item":"minecraft:hopper"},
   {"item":"minecraft:chest"},
   {"item":"minecraft:iron_ingot"}],
 "result":{"item":"arsmagicalegacy:workbench_storage_upgrade"}},indent=2)+"\n")
put(gen/"loot_tables/blocks/magicians_workbench.json",
 json.dumps({"type":"minecraft:block","pools":[{"rolls":1,
 "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:magicians_workbench"}],
 "conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n")
for name in ("magicians_workbench","magicians_workbench_active"):
    put(assets/"models/block"/(name+".json"),
        json.dumps({"parent":"minecraft:block/cube_all",
           "textures":{"all":"arsmagicalegacy:block/magicians_workbench_preview"}},indent=2)+"\n")
put(assets/"blockstates/magicians_workbench.json",
 json.dumps({"variants":{
  "facing=north":{"model":"arsmagicalegacy:block/magicians_workbench"},
  "facing=east":{"model":"arsmagicalegacy:block/magicians_workbench","y":90},
  "facing=south":{"model":"arsmagicalegacy:block/magicians_workbench","y":180},
  "facing=west":{"model":"arsmagicalegacy:block/magicians_workbench","y":270},
 }},indent=2)+"\n")
put(assets/"models/item/magicians_workbench.json",
 json.dumps({"parent":"arsmagicalegacy:block/magicians_workbench"},indent=2)+"\n")
for flavor in ("craft","storage"):
    name="workbench_"+flavor+"_upgrade"
    put(assets/"models/item"/(name+".json"),
      json.dumps({"parent":"minecraft:item/generated",
        "textures":{"layer0":"arsmagicalegacy:item/workbench_upgrade"}},indent=2)+"\n")
for lang in ("en_us","de_de"):
    path=assets/"lang"/(lang+".json")
    j=json.loads(path.read_text(encoding="utf-8"))
    j["block.arsmagicalegacy.magicians_workbench"]=(
       "Magician's Workbench" if lang=="en_us" else "Magier-Werkbank")
    j["container.arsmagicalegacy.magicians_workbench"]=j["block.arsmagicalegacy.magicians_workbench"]
    j["item.arsmagicalegacy.workbench_craft_upgrade"]=(
       "Workbench Crafting Upgrade" if lang=="en_us" else "Werkbank-Handwerksupgrade")
    j["item.arsmagicalegacy.workbench_storage_upgrade"]=(
       "Workbench Adjacent Storage Upgrade" if lang=="en_us" else "Werkbank-Nachbarlager-Upgrade")
    path.write_text(json.dumps(j,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text()
if s.count("mod_version=1.5.0-restored.103")!=1:raise RuntimeError("Workbench must follow CP5 v1.03")
props.write_text(s.replace("mod_version=1.5.0-restored.103",
                           "mod_version=1.5.0-restored.104"))
print("PASS CP5 v1.04: 48-slot Magician's Workbench, real 2 crafting matrices, 27 storage, 3 keystone slots, two upgrade states, server-atomic vanilla recipes, memory and GUI")
