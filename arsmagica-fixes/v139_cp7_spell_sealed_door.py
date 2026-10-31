#!/usr/bin/env python3
"""CP7 v1.39: authentic Spell-Sealed Door, spell item and component sequence.

Original sources: TileEntitySpellSealedDoor, ContainerSpellSealedDoor,
BlockSpellSealedDoor. 3 ghost rune template slots + one REAL spell-item
slot; flattened ordered spell components open for 40 ticks only if received
within a 10-tick sequence window. Forge SpellEvent.Cast.Component with
BlockHitResult is the actual server-side component input.
"""
from pathlib import Path
import json,sys,base64
if len(sys.argv)!=2:raise SystemExit("Usage: v139_cp7_spell_sealed_door.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
res=root/"src/main/resources"
def add(rel,text):
 p=src/rel
 if p.exists():raise RuntimeError("CP7 v139 duplicate "+rel)
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text,encoding="utf-8")
def patch(rel,old,new):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP7 v139 source drift in "+rel+": "+repr(old[:95]))
 p.write_text(s.replace(old,new,1),encoding="utf-8")

add("common/block/keystone/EclipseSpellSealedDoorBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellComponent;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.items.ItemStackHandler;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/** Original AM2 4 slots: 3 ghost runes (0..2) and physical Spell (3).
 * Never trusts the client for a key sequence. Spell registry and actual
 * spell stack NBT are the only authority for an accepted component.
 */
public final class EclipseSpellSealedDoorBlockEntity
        extends BlockEntity implements MenuProvider {
    private static final int OPEN_TICKS=40,WINDOW_TICKS=10,LIMIT=32;
    private final ItemStackHandler contents=new ItemStackHandler(4){
        @Override public int getSlotLimit(int slot){return 1;}
        @Override public boolean isItemValid(int slot,@NotNull ItemStack stack){
            if(slot<0 || slot>=4)return false;
            return slot<3 ? stack.getItem() instanceof ColoredRuneItem
                          : stack.is(AMItems.SPELL.get());
        }
        @Override protected void onContentsChanged(int slot){
            if(slot==3)rebuildSpellKey();
            EclipseSpellSealedDoorBlockEntity.this.setChanged();
        }
    };
    private List<ResourceLocation> spellKey=List.of();
    private final List<ResourceLocation> applied=new ArrayList<>();
    private long lastApplied=-1L;
    private long closeAt=-1L;
    public EclipseSpellSealedDoorBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.SPELL_SEALED_DOOR.get(),pos,state);
    }
    public ItemStackHandler inventory(){return contents;}
    public long getLockCode(){return EclipseKeystoneAccess.code(contents,0);}
    public boolean canAccess(Player player){
        return EclipseKeystoneAccess.authorized(player,getLockCode());
    }
    public List<ResourceLocation> key(){return List.copyOf(spellKey);}
    public int configuredLength(){return spellKey.size();}
    @Override public Component getDisplayName(){
        return Component.translatable("block.arsmagicalegacy.spell_sealed_door");
    }
    @Nullable @Override public AbstractContainerMenu createMenu(int id,Inventory inv,Player player){
        return canAccess(player) ? new EclipseSpellSealedDoorMenu(id,inv,this) : null;
    }
    public void rebuildSpellKey(){
        spellKey=List.of();
        applied.clear();lastApplied=-1L;
        ItemStack stack=contents.getStackInSlot(3);
        if(!stack.is(AMItems.SPELL.get()))return;
        try {
            var spell=ArsMagicaAPI.get().getSpellHelper().getSpell(stack.copy());
            if(!spell.isValid())return;
            List<ResourceLocation> sequence=new ArrayList<>();
            for(var part:spell.spellStack().parts()){
                if(part instanceof ISpellComponent component){
                    if(sequence.size()>=LIMIT)return;
                    sequence.add(component.getId());
                }
            }
            if(!sequence.isEmpty())spellKey=List.copyOf(sequence);
        }catch(RuntimeException ignored){
            // Malformed saved spell NBT must never crash world loading.
            spellKey=List.of();
        }
    }
    /** Invoked ONLY after Forge has targeted this block with a real
     * SpellEvent.Cast.Component; no arbitrary raw client packet accepted.
     */
    public boolean acceptComponent(ResourceLocation id,long now){
        if(id==null || spellKey.isEmpty() || level==null || level.isClientSide
            || !level.hasChunkAt(worldPosition) || now<0)return false;
        if(lastApplied<0 || now-lastApplied>WINDOW_TICKS || now<lastApplied)
            applied.clear();
        lastApplied=now;
        // A wrong or overflowing component resets the chain, but may
        // also start a new chain when it matches the first component.
        int at=applied.size();
        if(at>=spellKey.size() || !spellKey.get(at).equals(id)){
            applied.clear();
            if(!spellKey.get(0).equals(id))return false;
        }
        applied.add(id);
        if(applied.size()!=spellKey.size())return false;
        applied.clear();lastApplied=-1L;
        closeAt=now+OPEN_TICKS;
        setOpenState(true);
        setChanged();
        return true;
    }
    private void setOpenState(boolean open){
        if(level==null || level.isClientSide || !level.hasChunkAt(worldPosition))return;
        BlockState state=level.getBlockState(worldPosition);
        if(state.is(AMBlocks.SPELL_SEALED_DOOR.get()) &&
           state.hasProperty(DoorBlock.OPEN) &&
           state.getValue(DoorBlock.OPEN)!=open)
            level.setBlock(worldPosition,state.setValue(DoorBlock.OPEN,open),3);
    }
    public static void serverTick(ServerLevel level,BlockPos pos,
                                  EclipseSpellSealedDoorBlockEntity be){
        long now=level.getGameTime();
        if(be.lastApplied>=0 && now-be.lastApplied>WINDOW_TICKS){
            be.applied.clear();be.lastApplied=-1L;
        }
        if(be.closeAt>=0 && now>=be.closeAt){
            be.closeAt=-1L;
            be.applied.clear();be.lastApplied=-1L;
            be.setOpenState(false);be.setChanged();
        }
    }
    @Override public void onLoad(){
        super.onLoad();
        // Safe restart: never leave an unlocked/open Spell Door because
        // a 40-tick countdown was stored in an old session.
        if(level!=null && !level.isClientSide){
            closeAt=-1L;applied.clear();lastApplied=-1L;
            setOpenState(false);
        }
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        tag.put("cp7_sealed_inventory",contents.serializeNBT());
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        // The NBT Size field is attacker-controlled. Rebuild only four
        // allowed slots; ghosts must be legal runes, spell a real SpellItem.
        for(int i=0;i<4;i++)contents.setStackInSlot(i,ItemStack.EMPTY);
        if(tag.contains("cp7_sealed_inventory",Tag.TAG_COMPOUND)){
            ListTag entries=tag.getCompound("cp7_sealed_inventory")
                .getList("Items",Tag.TAG_COMPOUND);
            for(int i=0;i<Math.min(entries.size(),16);i++){
                CompoundTag entry=entries.getCompound(i);
                int slot=entry.getByte("Slot")&255;
                if(slot>=4 || !contents.getStackInSlot(slot).isEmpty())continue;
                ItemStack stack=ItemStack.of(entry);
                if(stack.getCount()==1 && contents.isItemValid(slot,stack))
                    contents.setStackInSlot(slot,stack);
            }
        }
        rebuildSpellKey();
        applied.clear();lastApplied=-1L;closeAt=-1L;
    }
}
""")
add("common/block/keystone/EclipseSpellSealedDoorBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraftforge.network.NetworkHooks;
import org.jetbrains.annotations.Nullable;

/** Not manually toggleable: only a real matching ordered component cast
 * opens the door. Sneak with authorized Keystone opens config GUI.
 */
public final class EclipseSpellSealedDoorBlock extends DoorBlock implements EntityBlock {
    public EclipseSpellSealedDoorBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.IRON_DOOR)
            .strength(2.5f,2f),BlockSetType.IRON);
    }
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return state.getValue(HALF)==DoubleBlockHalf.LOWER
            ?new EclipseSpellSealedDoorBlockEntity(pos,state):null;
    }
    @Nullable @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(
        Level level,BlockState state,BlockEntityType<T> type){
        if(level.isClientSide || state.getValue(HALF)!=DoubleBlockHalf.LOWER ||
            type!=com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities
                .SPELL_SEALED_DOOR.get())return null;
        return (world,pos,st,be)->{
            if(be instanceof EclipseSpellSealedDoorBlockEntity sealed)
                EclipseSpellSealedDoorBlockEntity.serverTick((ServerLevel)world,pos,sealed);
        };
    }
    /** Original BlockSpellSealedDoor ignores redstone-neighbor changes.
     * The door opens only after the complete spell-component sequence.
     */
    @Override public void neighborChanged(BlockState state,Level level,
            BlockPos pos,net.minecraft.world.level.block.Block neighbor,
            BlockPos from,boolean moving){
        // Intentionally no vanilla DoorBlock powered-open logic.
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
        Player player,InteractionHand hand,BlockHitResult hit){
        if(!player.isShiftKeyDown())return InteractionResult.CONSUME;
        BlockPos bottom=state.getValue(HALF)==DoubleBlockHalf.UPPER?pos.below():pos;
        if(level.isClientSide)return InteractionResult.SUCCESS;
        if(!level.hasChunkAt(bottom) ||
           !(level.getBlockEntity(bottom) instanceof EclipseSpellSealedDoorBlockEntity be))
            return InteractionResult.FAIL;
        if(!be.canAccess(player)){
            player.displayClientMessage(Component.translatable(
                "message.arsmagicalegacy.keystone_lock_denied"),true);
            return InteractionResult.CONSUME;
        }
        if(player instanceof ServerPlayer server)
            NetworkHooks.openScreen(server,be,buf->buf.writeBlockPos(bottom));
        return InteractionResult.CONSUME;
    }
    @Override public void onRemove(BlockState old,Level level,BlockPos pos,
                BlockState next,boolean moving){
        if(!old.is(next.getBlock()) && !level.isClientSide &&
           old.getValue(HALF)==DoubleBlockHalf.LOWER &&
           level.getBlockEntity(pos) instanceof EclipseSpellSealedDoorBlockEntity be){
            ItemStack stack=be.inventory().extractItem(3,1,false);
            if(!stack.isEmpty())popResource(level,pos,stack);
        }
        super.onRemove(old,level,pos,next,moving);
    }
}
""".replace("import net.minecraft.world.InteractionHand;","import net.minecraft.world.InteractionHand;\nimport net.minecraft.world.item.ItemStack;"))
add("common/block/keystone/EclipseSpellSealedDoorSpellListener.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.event.SpellEvent;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** No fake onRightClick password: this uses the real Cast.Component event
 * that SpellHelper invokes for every genuine server-side spell component.
 */
@Mod.EventBusSubscriber(modid=ArsMagicaAPI.MOD_ID,bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseSpellSealedDoorSpellListener {
    private EclipseSpellSealedDoorSpellListener(){}
    @SubscribeEvent public static void onComponent(SpellEvent.Cast.Component event){
        if(!(event.getEntity().level() instanceof ServerLevel world) ||
           !(event.getTarget() instanceof BlockHitResult hit))return;
        BlockPos pos=hit.getBlockPos();
        if(!world.hasChunkAt(pos))return;
        var state=world.getBlockState(pos);
        if(!state.is(AMBlocks.SPELL_SEALED_DOOR.get()))return;
        if(state.getValue(DoorBlock.HALF)==DoubleBlockHalf.UPPER)
            pos=pos.below();
        if(!world.hasChunkAt(pos))return;
        if(world.getBlockEntity(pos) instanceof EclipseSpellSealedDoorBlockEntity be)
            be.acceptComponent(event.getComponent().getId(),world.getGameTime());
    }
}
""")

patch("common/init/AMBlocks.java",
'    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneDoorBlock> KEYSTONE_DOOR = BLOCKS.register("keystone_door", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneDoorBlock::new);',
'    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorBlock> SPELL_SEALED_DOOR = BLOCKS.register("spell_sealed_door", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorBlock::new);\n    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneDoorBlock> KEYSTONE_DOOR = BLOCKS.register("keystone_door", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneDoorBlock::new);')
patch("common/init/AMItems.java",
'    RegistryObject<BlockItem>                    KEYSTONE_DOOR                   = registerBlockItem64(AMBlocks.KEYSTONE_DOOR);',
'    RegistryObject<BlockItem>                    SPELL_SEALED_DOOR              = registerBlockItem64(AMBlocks.SPELL_SEALED_DOOR);\n    RegistryObject<BlockItem>                    KEYSTONE_DOOR                   = registerBlockItem64(AMBlocks.KEYSTONE_DOOR);')
patch("common/init/AMBlockEntities.java",
'    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockBlockEntity>> KEYSTONE_LOCK = BLOCK_ENTITY_TYPES.register("keystone_lock", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockBlockEntity::new, AMBlocks.KEYSTONE_DOOR.get(), AMBlocks.KEYSTONE_TRAPDOOR.get()).build(null));',
'    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorBlockEntity>> SPELL_SEALED_DOOR = BLOCK_ENTITY_TYPES.register("spell_sealed_door", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorBlockEntity::new, AMBlocks.SPELL_SEALED_DOOR.get()).build(null));\n    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockBlockEntity>> KEYSTONE_LOCK = BLOCK_ENTITY_TYPES.register("keystone_lock", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockBlockEntity::new, AMBlocks.KEYSTONE_DOOR.get(), AMBlocks.KEYSTONE_TRAPDOOR.get()).build(null));')

# Register a spell-sealed door with modern door model variants from CP7 v1.37.
asset=res/"assets/arsmagicalegacy"
srcstates=json.loads((asset/"blockstates/keystone_door.json").read_text(encoding="utf-8"))
(target:=asset/"blockstates/spell_sealed_door.json").write_text(
    json.dumps(srcstates,indent=2)+"\n",encoding="utf-8")
item=asset/"models/item/spell_sealed_door.json"
item.write_text(json.dumps({"parent":"arsmagicalegacy:block/keystone_door_bottom"},indent=2)+"\n",encoding="utf-8")
loot=res/"data/arsmagicalegacy/loot_tables/blocks/spell_sealed_door.json"
loot.parent.mkdir(parents=True,exist_ok=True)
loot.write_text(json.dumps({"type":"minecraft:block","pools":[{
  "rolls":1,"entries":[{"type":"minecraft:item","name":"arsmagicalegacy:spell_sealed_door"}],
  "conditions":[{"condition":"minecraft:block_state_property",
     "block":"arsmagicalegacy:spell_sealed_door","properties":{"half":"lower"}}]}]},indent=2)+"\n",encoding="utf-8")

# GUI art will be installed by v1.40.
props=root/"gradle.properties"
text=props.read_text(encoding="utf-8")
if text.count("mod_version=1.5.0-restored.138")!=1:
 raise RuntimeError("CP7 v1.39 requires v1.38")
props.write_text(text.replace("mod_version=1.5.0-restored.138",
                               "mod_version=1.5.0-restored.139"),encoding="utf-8")
print("CP7 v1.39: real four-slot Spell-Sealed Door, event-bound component ordering, 10t chain / 40t opening, safe auto-close, saved real spell")
