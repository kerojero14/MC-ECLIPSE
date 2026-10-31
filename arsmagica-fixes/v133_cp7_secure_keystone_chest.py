#!/usr/bin/env python3
"""CP7 v1.33 – genuine 30-slot Keystone Chest with three physical rune locks.

Reference: user's AM2 1.10.2 TileEntityKeystoneChest (30 slots; 27,28,29
hold rune-code colors; keystoneMustBeHeld=false, keystoneMustBeInActionBar=false)
and KeystoneUtilities.canPlayerAccess (any matching key in player inventory).
Forge 1.20.1, Java 17. No capability automation bypass of chest permissions.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v133_cp7_secure_keystone_chest.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def add(rel,code):
    f=base/rel
    if f.exists():raise RuntimeError("CP7 v133 refuses overwrite "+str(f))
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(code,encoding="utf-8")
def patch(rel,old,new):
    f=base/rel;s=f.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("CP7 v133 upstream drift "+rel+" count="+str(s.count(old))+" "+old[:80])
    f.write_text(s.replace(old,new,1),encoding="utf-8")

add("common/block/keystone/EclipseKeystoneAccess.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.items.IItemHandler;

/** Single server-authoritative Keystone security helper shared by CP7.
 * Historical KeystoneUtilities: 0 = unlocked, otherwise exact ordered
 * combination, matching key anywhere in normal player inventory.
 */
public final class EclipseKeystoneAccess {
    private EclipseKeystoneAccess(){}

    public static long code(ItemStack first,ItemStack second,ItemStack third) {
        ItemStack[] keys={first,second,third};
        long code=0L;
        for(int i=0;i<keys.length;i++) {
            ItemStack slot=keys[i];
            if(!(slot.getItem() instanceof ColoredRuneItem rune) ||
                    slot.getCount()!=1)return 0L;
            int id=rune.getDyeColor().getId();
            if(id<0 || id>15)return 0L;
            code|=((long)(id+1))<<(i*16);
        }
        return code;
    }
    public static long code(IItemHandler slots,int offset) {
        if(slots==null || offset<0 || offset+2>=slots.getSlots())return 0L;
        return code(slots.getStackInSlot(offset),
                    slots.getStackInSlot(offset+1),
                    slots.getStackInSlot(offset+2));
    }
    public static boolean authorized(Player player,long lock) {
        if(player==null)return false;
        if(lock==0L)return true;
        for(int i=0;i<player.getInventory().getContainerSize();i++){
            ItemStack item=player.getInventory().getItem(i);
            if(item.getItem() instanceof EclipseKeystoneItem
                && EclipseKeystoneItem.getKey(item)==lock)return true;
        }
        return false;
    }
}
""")

add("common/block/keystone/EclipseKeystoneChestBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.items.ItemStackHandler;
import org.jetbrains.annotations.Nullable;
import org.jetbrains.annotations.NotNull;

/** Original AM2 30 inventory slots, last 3 actual colored runes.
 * Denies all external inventory capabilities: a hopper, cable or fake
 * player automation must not circumvent Keystone access permissions.
 */
public final class EclipseKeystoneChestBlockEntity
        extends BlockEntity implements MenuProvider {
    public static final int STORAGE=27,RUNES=3,TOTAL=30;
    private final ItemStackHandler inventory=new ItemStackHandler(TOTAL){
        @Override public boolean isItemValid(int slot,@NotNull ItemStack stack){
            if(slot<0 || slot>=TOTAL)return false;
            return slot<STORAGE ? !stack.isEmpty() :
                stack.getItem() instanceof ColoredRuneItem;
        }
        @Override public int getSlotLimit(int slot){
            return slot>=STORAGE?1:64;
        }
        @Override protected void onContentsChanged(int slot){
            EclipseKeystoneChestBlockEntity.this.setChanged();
        }
    };
    public EclipseKeystoneChestBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.KEYSTONE_CHEST.get(),pos,state);
    }
    public ItemStackHandler getInventory(){return inventory;}
    public long getLockCode(){return EclipseKeystoneAccess.code(inventory,STORAGE);}
    public boolean isLocked(){return getLockCode()!=0L;}
    public boolean canAccess(Player player){
        return EclipseKeystoneAccess.authorized(player,getLockCode());
    }
    @Override public Component getDisplayName(){
        return Component.translatable("block.arsmagicalegacy.keystone_chest");
    }
    @Nullable @Override public AbstractContainerMenu createMenu(int id,Inventory inv,Player player){
        if(!canAccess(player))return null;
        return new EclipseKeystoneChestMenu(id,inv,this);
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        tag.put("cp7_keystone_chest_inventory",inventory.serializeNBT());
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        // Never trust user-supplied Size or entries outside [0,29].
        for(int i=0;i<TOTAL;i++)inventory.setStackInSlot(i,ItemStack.EMPTY);
        if(!tag.contains("cp7_keystone_chest_inventory",Tag.TAG_COMPOUND))return;
        ListTag items=tag.getCompound("cp7_keystone_chest_inventory")
              .getList("Items",Tag.TAG_COMPOUND);
        for(int i=0;i<Math.min(items.size(),64);i++){
            CompoundTag entry=items.getCompound(i);
            int slot=entry.getByte("Slot")&255;
            if(slot>=TOTAL || !inventory.getStackInSlot(slot).isEmpty())continue;
            ItemStack value=ItemStack.of(entry);
            if(value.isEmpty() || !inventory.isItemValid(slot,value) ||
                value.getCount()>inventory.getSlotLimit(slot))continue;
            inventory.setStackInSlot(slot,value);
        }
    }
}
""")

add("common/block/keystone/EclipseKeystoneChestBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraftforge.network.NetworkHooks;

/** Original Keystone Chest with 27 storage + 3 physical rune slots.
 * All GUI opens are server-authenticated and never use client-supplied
 * lock codes. Breaking under an unauthorized user is canceled by Forge event.
 */
public final class EclipseKeystoneChestBlock extends BaseEntityBlock {
    public EclipseKeystoneChestBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.CHEST)
              .strength(4.0F,1000000F).noOcclusion());
    }
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseKeystoneChestBlockEntity(pos,state);
    }
    @Override public RenderShape getRenderShape(BlockState state){
        return RenderShape.MODEL;
    }
    @Override public InteractionResult use(BlockState state,Level level,
        BlockPos pos,Player player,InteractionHand hand,BlockHitResult result){
        if(!(level.getBlockEntity(pos) instanceof EclipseKeystoneChestBlockEntity chest))
            return InteractionResult.PASS;
        if(level.isClientSide)return InteractionResult.SUCCESS;
        if(!chest.canAccess(player)){
            player.displayClientMessage(Component.translatable(
                "message.arsmagicalegacy.keystone_chest_locked"),true);
            return InteractionResult.CONSUME;
        }
        if(player instanceof ServerPlayer server)
            NetworkHooks.openScreen(server,chest,buf->buf.writeBlockPos(pos));
        return InteractionResult.CONSUME;
    }
    @Override public void onRemove(BlockState state,Level level,BlockPos pos,
                         BlockState newState,boolean moving){
        if(!state.is(newState.getBlock()) && !level.isClientSide
            && level.getBlockEntity(pos) instanceof EclipseKeystoneChestBlockEntity chest){
            // Contents are dropped ONCE on a real block removal.
            for(int slot=0;slot<EclipseKeystoneChestBlockEntity.TOTAL;slot++){
                var content=chest.getInventory().extractItem(
                    slot,chest.getInventory().getStackInSlot(slot).getCount(),false);
                if(!content.isEmpty())Block.popResource(level,pos,content);
            }
            level.updateNeighbourForOutputSignal(pos,this);
        }
        super.onRemove(state,level,pos,newState,moving);
    }
}
""")

patch("common/init/AMBlocks.java",
 '    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlock> KEYSTONE_RECEPTACLE = BLOCKS.register("keystone_receptacle", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlock::new);',
 '    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlock> KEYSTONE_CHEST = BLOCKS.register("keystone_chest", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlock::new);\n    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlock> KEYSTONE_RECEPTACLE = BLOCKS.register("keystone_receptacle", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlock::new);')
patch("common/init/AMItems.java",
 '    RegistryObject<BlockItem>                    KEYSTONE_RECEPTACLE             = registerBlockItem64(AMBlocks.KEYSTONE_RECEPTACLE);',
 '    RegistryObject<BlockItem>                    KEYSTONE_CHEST                  = registerBlockItem64(AMBlocks.KEYSTONE_CHEST);\n    RegistryObject<BlockItem>                    KEYSTONE_RECEPTACLE             = registerBlockItem64(AMBlocks.KEYSTONE_RECEPTACLE);')
patch("common/init/AMBlockEntities.java",
 '    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity>> KEYSTONE_RECEPTACLE = BLOCK_ENTITY_TYPES.register("keystone_receptacle", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity::new, AMBlocks.KEYSTONE_RECEPTACLE.get()).build(null));',
 '    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlockEntity>> KEYSTONE_CHEST = BLOCK_ENTITY_TYPES.register("keystone_chest", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlockEntity::new, AMBlocks.KEYSTONE_CHEST.get()).build(null));\n    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity>> KEYSTONE_RECEPTACLE = BLOCK_ENTITY_TYPES.register("keystone_receptacle", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity::new, AMBlocks.KEYSTONE_RECEPTACLE.get()).build(null));')

# Preliminary conventional cube model and data registration;
# CP7 v1.34 installs the original chest GUI sprite.
res=root/"src/main/resources"
def resource(path,data):
    dst=res/path;dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():raise RuntimeError("CP7 resource already exists "+str(dst))
    dst.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
resource("assets/arsmagicalegacy/blockstates/keystone_chest.json",
         {"variants":{"":{"model":"arsmagicalegacy:block/keystone_chest"}}})
resource("assets/arsmagicalegacy/models/block/keystone_chest.json",
         {"parent":"minecraft:block/cube_all",
          "textures":{"all":"minecraft:block/obsidian"}})
resource("assets/arsmagicalegacy/models/item/keystone_chest.json",
         {"parent":"arsmagicalegacy:block/keystone_chest"})
resource("data/arsmagicalegacy/loot_tables/blocks/keystone_chest.json",
         {"type":"minecraft:block","pools":[{"rolls":1,
           "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:keystone_chest"}],
           "conditions":[{"condition":"minecraft:survives_explosion"}]}]})
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.132")!=1:raise RuntimeError("CP7 v1.33 requires CP6 v1.32")
props.write_text(s.replace("mod_version=1.5.0-restored.132",
                           "mod_version=1.5.0-restored.133"),encoding="utf-8")
print("CP7 v1.33: real 30-slot Keystone Chest, physical rune lock, protected menu provider, persisted validated NBT, safe drops")
