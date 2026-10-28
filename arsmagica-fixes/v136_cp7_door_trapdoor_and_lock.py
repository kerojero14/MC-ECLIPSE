#!/usr/bin/env python3
"""CP7 v1.36 – real server-secured Keystone Door and Keystone Trapdoor.

Original 1.10.2 BlockKeystoneDoor/BlockKeystoneTrapdoor,
TileEntityKeystoneDoor: THREE ghost rune slots and matching Keystone
anywhere in inventory. Normal right click toggles access-controlled door;
sneak-right click opens the three-rune lock configuration GUI (v1.37).
Breaking either block is denied to anyone without matching key.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v136_cp7_keystone_door_trapdoor.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def add(rel,source):
    p=base/rel
    if p.exists():raise RuntimeError("CP7 v136 collision "+rel)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(source,encoding="utf-8")
def patch(rel,old,new):
    p=base/rel;s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("CP7 v136 drift "+rel+" / "+old[:110])
    p.write_text(s.replace(old,new,1),encoding="utf-8")

add("common/block/keystone/EclipseKeystoneLockBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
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
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

/** Original TileEntityKeystoneDoor: exactly 3 ghost rune templates.
 * Trapdoor shares the same historical access/registration contract.
 * No item automation capability: otherwise it bypasses player rights.
 */
public final class EclipseKeystoneLockBlockEntity extends BlockEntity
        implements MenuProvider {
    private final ItemStackHandler runeTemplates=new ItemStackHandler(3){
        @Override public boolean isItemValid(int slot,@NotNull ItemStack stack){
            return slot>=0 && slot<3 && stack.getItem() instanceof ColoredRuneItem;
        }
        @Override public int getSlotLimit(int slot){return 1;}
        @Override protected void onContentsChanged(int slot){
            EclipseKeystoneLockBlockEntity.this.setChanged();
        }
    };
    public EclipseKeystoneLockBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.KEYSTONE_LOCK.get(),pos,state);
    }
    public ItemStackHandler runes(){return runeTemplates;}
    public long getLockCode(){return EclipseKeystoneAccess.code(runeTemplates,0);}
    public boolean canAccess(Player player){
        return EclipseKeystoneAccess.authorized(player,getLockCode());
    }
    @Override public Component getDisplayName(){
        return getBlockState().is(AMBlocks.KEYSTONE_DOOR.get())
          ? Component.translatable("block.arsmagicalegacy.keystone_door")
          : Component.translatable("block.arsmagicalegacy.keystone_trapdoor");
    }
    @Nullable @Override public AbstractContainerMenu createMenu(int id,Inventory inv,Player player){
        return canAccess(player)?new EclipseKeystoneLockMenu(id,inv,this):null;
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        tag.put("cp7_keystone_lock_runes",runeTemplates.serializeNBT());
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        for(int i=0;i<3;i++)runeTemplates.setStackInSlot(i,ItemStack.EMPTY);
        if(!tag.contains("cp7_keystone_lock_runes",Tag.TAG_COMPOUND))return;
        ListTag entries=tag.getCompound("cp7_keystone_lock_runes")
               .getList("Items",Tag.TAG_COMPOUND);
        for(int i=0;i<Math.min(16,entries.size());i++){
            CompoundTag entry=entries.getCompound(i);
            int slot=entry.getByte("Slot")&255;
            if(slot>=3 || !runeTemplates.getStackInSlot(slot).isEmpty())continue;
            ItemStack item=ItemStack.of(entry);
            if(item.getCount()==1 && runeTemplates.isItemValid(slot,item))
                runeTemplates.setStackInSlot(slot,item);
        }
    }
}
""")

add("common/block/keystone/EclipseKeystoneDoorBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraftforge.network.NetworkHooks;

/** Actual two-block DoorBlock, not a cube fake. Only LOWER stores rune NBT.
 * Matching Keystone may be in ANY normal inventory slot (original AM2).
 */
public final class EclipseKeystoneDoorBlock extends DoorBlock implements EntityBlock {
    public EclipseKeystoneDoorBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.IRON_DOOR)
           .strength(4f,1000000f),BlockSetType.OAK);
    }
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return state.getValue(HALF)==DoubleBlockHalf.LOWER
              ? new EclipseKeystoneLockBlockEntity(pos,state):null;
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
                   Player player,InteractionHand hand,BlockHitResult hit){
        BlockPos bottom=state.getValue(HALF)==DoubleBlockHalf.UPPER?pos.below():pos;
        if(level.isClientSide)return InteractionResult.SUCCESS;
        if(!level.hasChunkAt(bottom) ||
           !(level.getBlockEntity(bottom) instanceof EclipseKeystoneLockBlockEntity lock))
            return InteractionResult.FAIL;
        if(!lock.canAccess(player)){
            player.displayClientMessage(Component.translatable(
                "message.arsmagicalegacy.keystone_lock_denied"),true);
            return InteractionResult.CONSUME;
        }
        if(player.isShiftKeyDown()){
            if(player instanceof ServerPlayer server)
                NetworkHooks.openScreen(server,lock,buf->buf.writeBlockPos(bottom));
            return InteractionResult.CONSUME;
        }
        return super.use(state,level,pos,player,hand,hit);
    }
}
""")

add("common/block/keystone/EclipseKeystoneTrapdoorBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraftforge.network.NetworkHooks;

/** Forge 1.20.1 genuine TrapDoorBlock with persistent 3-rune ghost key. */
public final class EclipseKeystoneTrapdoorBlock extends TrapDoorBlock implements EntityBlock {
    public EclipseKeystoneTrapdoorBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.IRON_TRAPDOOR)
            .strength(4f,1000000f),BlockSetType.OAK);
    }
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseKeystoneLockBlockEntity(pos,state);
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
                     Player player,InteractionHand hand,BlockHitResult hit){
        if(level.isClientSide)return InteractionResult.SUCCESS;
        if(!level.hasChunkAt(pos) ||
           !(level.getBlockEntity(pos) instanceof EclipseKeystoneLockBlockEntity lock))
            return InteractionResult.FAIL;
        if(!lock.canAccess(player)){
            player.displayClientMessage(Component.translatable(
                "message.arsmagicalegacy.keystone_lock_denied"),true);
            return InteractionResult.CONSUME;
        }
        if(player.isShiftKeyDown()){
            if(player instanceof ServerPlayer server)
                NetworkHooks.openScreen(server,lock,buf->buf.writeBlockPos(pos));
            return InteractionResult.CONSUME;
        }
        return super.use(state,level,pos,player,hand,hit);
    }
}
""")

patch("common/init/AMBlocks.java",
'    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlock> KEYSTONE_CHEST = BLOCKS.register("keystone_chest", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlock::new);',
'    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneDoorBlock> KEYSTONE_DOOR = BLOCKS.register("keystone_door", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneDoorBlock::new);\n    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneTrapdoorBlock> KEYSTONE_TRAPDOOR = BLOCKS.register("keystone_trapdoor", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneTrapdoorBlock::new);\n    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlock> KEYSTONE_CHEST = BLOCKS.register("keystone_chest", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlock::new);')
patch("common/init/AMItems.java",
'    RegistryObject<BlockItem>                    KEYSTONE_CHEST                  = registerBlockItem64(AMBlocks.KEYSTONE_CHEST);',
'    RegistryObject<BlockItem>                    KEYSTONE_DOOR                   = registerBlockItem64(AMBlocks.KEYSTONE_DOOR);\n    RegistryObject<BlockItem>                    KEYSTONE_TRAPDOOR               = registerBlockItem64(AMBlocks.KEYSTONE_TRAPDOOR);\n    RegistryObject<BlockItem>                    KEYSTONE_CHEST                  = registerBlockItem64(AMBlocks.KEYSTONE_CHEST);')
patch("common/init/AMBlockEntities.java",
'    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlockEntity>> KEYSTONE_CHEST = BLOCK_ENTITY_TYPES.register("keystone_chest", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlockEntity::new, AMBlocks.KEYSTONE_CHEST.get()).build(null));',
'    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockBlockEntity>> KEYSTONE_LOCK = BLOCK_ENTITY_TYPES.register("keystone_lock", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockBlockEntity::new, AMBlocks.KEYSTONE_DOOR.get(), AMBlocks.KEYSTONE_TRAPDOOR.get()).build(null));\n    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlockEntity>> KEYSTONE_CHEST = BLOCK_ENTITY_TYPES.register("keystone_chest", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestBlockEntity::new, AMBlocks.KEYSTONE_CHEST.get()).build(null));')

patch("common/block/keystone/EclipseKeystoneBreakProtection.java",
'        if(!event.getState().is(AMBlocks.KEYSTONE_RECEPTACLE.get()))return;',
'''        if(event.getState().is(AMBlocks.KEYSTONE_DOOR.get()) ||
             event.getState().is(AMBlocks.KEYSTONE_TRAPDOOR.get())){
            var player=event.getPlayer();
            if(player==null || player.level().isClientSide())return;
            BlockPos keyPos=event.getPos();
            if(event.getState().is(AMBlocks.KEYSTONE_DOOR.get()) &&
               event.getState().getValue(net.minecraft.world.level.block.DoorBlock.HALF)
               ==net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER)
                keyPos=keyPos.below();
            if(player.level().hasChunkAt(keyPos)
                 && player.level().getBlockEntity(keyPos)
                       instanceof EclipseKeystoneLockBlockEntity be
                 && !be.canAccess(player)){
                event.setCanceled(true);
                player.displayClientMessage(Component.translatable(
                    "message.arsmagicalegacy.keystone_lock_denied"),true);
            }
            return;
        }
        if(!event.getState().is(AMBlocks.KEYSTONE_RECEPTACLE.get()))return;''')
# Import BlockPos into existing BreakProtection helper
patch("common/block/keystone/EclipseKeystoneBreakProtection.java",
"import net.minecraft.network.chat.Component;",
"import net.minecraft.network.chat.Component;\nimport net.minecraft.core.BlockPos;")

props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.135")!=1:raise RuntimeError("CP7 v1.36 must follow v1.35")
props.write_text(s.replace("mod_version=1.5.0-restored.135",
                           "mod_version=1.5.0-restored.136"),encoding="utf-8")
print("CP7 v1.36: real double-height Keystone Door and Trapdoor, lockable 3-ghost rune BE and server-secure break/activation")
