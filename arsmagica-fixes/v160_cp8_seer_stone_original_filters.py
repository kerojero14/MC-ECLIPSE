#!/usr/bin/env python3
"""CP8 v1.60 – functional Seer Stone target Focus consumer, power and Keystone.

Original AM2 TileEntitySeerStone: slot0 tier radius (5/10/15), slot1
entity-filter Focus, slots2..4 ordered rune lock, detection every 20 ticks,
LIGHT Etherium, emits redstone while seeing an allowed target.
1.20.1 port uses loaded local CP4 Mana Batteries within 6 blocks, without
loading chunks, until full historical graph/GUI parity is runtime-audited.
No Forge Actions or JAR build.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v160_cp8_seer_stone_original_filters.py upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
base=java/"common/block/seer";base.mkdir(parents=True,exist_ok=True)
def create(name,body):
 p=base/name
 if p.exists():raise RuntimeError("CP8 Seer duplicate file "+name)
 p.write_text(body,encoding="utf-8")
def patch(rel,old,new):
 p=java/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP8 Seer registry drift "+rel+" "+repr(old[:95]))
 p.write_text(s.replace(old,new,1),encoding="utf-8")

create("EclipseSeerStoneBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.seer;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneAccess;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.items.ItemStackHandler;

public final class EclipseSeerStoneBlockEntity extends BlockEntity {
    private static final int CHECK_INTERVAL=20;
    // Original SeerStone has five physical slots. No fake virtual items.
    // Current interaction is server-side direct insertion/removal until
    // the old 1.10.2 menu layout is reproduced.
    private final ItemStackHandler items=new ItemStackHandler(5){
        @Override public boolean isItemValid(int slot,ItemStack stack){
            if(stack.isEmpty() || stack.getCount()!=1)return false;
            if(slot==0)return stack.getItem() instanceof EclipseFocusItem;
            if(slot==1)return stack.getItem() instanceof EclipseAuxFocusItem aux
                && (aux.kind()==EclipseAuxFocusItem.Kind.PLAYER
                    ||aux.kind()==EclipseAuxFocusItem.Kind.CREATURE
                    ||aux.kind()==EclipseAuxFocusItem.Kind.ITEM
                    ||aux.kind()==EclipseAuxFocusItem.Kind.MONSTER);
            return slot>=2 && slot<=4 && stack.getItem() instanceof ColoredRuneItem;
        }
        @Override protected void onContentsChanged(int slot){
            EclipseSeerStoneBlockEntity.this.setChanged();
        }
    };
    private boolean sight;
    private boolean inverted;
    public EclipseSeerStoneBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.SEER_STONE.get(),pos,state);
    }
    public ItemStackHandler inventory(){return items;}
    public boolean hasSight(){return sight;}
    public boolean inverted(){return inverted;}
    public void toggleInverted(){
        inverted=!inverted;
        setChanged();
    }
    public long runeCode(){return EclipseKeystoneAccess.code(items,2);}
    public int range(){
        int tier=EclipseFocusItem.getFocusLevel(items.getStackInSlot(0));
        return tier<0?0:Math.min(15,(tier+1)*5);
    }
    private boolean targetAllowed(Entity entity){
        if(!EclipseAuxFocusItem.matches(items.getStackInSlot(1),entity))return false;
        long code=runeCode();
        if(code==0)return true;
        if(inverted)return entity instanceof Player player
            && EclipseKeystoneAccess.authorized(player,code);
        return !(entity instanceof Player player)
            || !EclipseKeystoneAccess.authorized(player,code);
    }
    // LIGHT Etherium-only read-only gate and single-unit atomic consumption;
    // this provisional limited-radius battery route avoids fake free energy.
    private boolean payLight(Level level,BlockPos pos){
        for(BlockPos candidate:BlockPos.betweenClosed(pos.offset(-6,-6,-6),pos.offset(6,6,6))){
            if(candidate.distSqr(pos)>36 || !level.hasChunkAt(candidate))continue;
            var entity=level.getBlockEntity(candidate);
            if(!(entity instanceof EclipseManaBatteryBlockEntity battery))continue;
            if(battery.getStored(EtheriumType.LIGHT)<1)continue;
            var provider=EtheriumHelper.instance().getEtheriumProvider(battery).orElse(null);
            if(provider!=null && provider.getType()==EtheriumType.LIGHT
                && provider.getAmount()>=1 && provider.consume(level,pos,1)==1)
                return true;
        }
        return false;
    }
    public static void serverTick(Level level,BlockPos pos,BlockState state,
                                  EclipseSeerStoneBlockEntity stone){
        if(level.isClientSide() || level.getGameTime()%CHECK_INTERVAL!=0)return;
        int range=stone.range();
        boolean next=false;
        if(range>0 && !stone.items.getStackInSlot(1).isEmpty()
           && stone.payLight(level,pos)){
            AABB bounds=new AABB(pos).inflate(range);
            next=!level.getEntitiesOfClass(Entity.class,bounds,
                       stone::targetAllowed).isEmpty();
        }
        if(next!=stone.sight){
            stone.sight=next;
            stone.setChanged();
            level.updateNeighborsAt(pos,state.getBlock());
        }
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        tag.put("cp8_seer_slots",items.serializeNBT());
        tag.putBoolean("cp8_seer_inverted",inverted);
        // SIGHT deliberately not persisted: needs new real power+detection.
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        sight=false; inverted=tag.getBoolean("cp8_seer_inverted");
        if(tag.contains("cp8_seer_slots",10))
            items.deserializeNBT(tag.getCompound("cp8_seer_slots"));
        for(int i=0;i<5;i++){
            ItemStack stack=items.getStackInSlot(i);
            if(!stack.isEmpty() && (!items.isItemValid(i,stack)||stack.getCount()!=1))
                items.setStackInSlot(i,ItemStack.EMPTY);
        }
    }
}
""")
create("EclipseSeerStoneBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.seer;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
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
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;

public final class EclipseSeerStoneBlock extends BaseEntityBlock {
    public EclipseSeerStoneBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.GLASS).strength(2f).noOcclusion());
    }
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseSeerStoneBlockEntity(pos,state);
    }
    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}
    @Nullable @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(
          Level level,BlockState state,BlockEntityType<T> type){
        return level.isClientSide?null:createTickerHelper(type,AMBlockEntities.SEER_STONE.get(),
                 EclipseSeerStoneBlockEntity::serverTick);
    }
    @Override public boolean isSignalSource(BlockState state){return true;}
    @Override public int getSignal(BlockState state,BlockGetter level,BlockPos pos,Direction direction){
        return level.getBlockEntity(pos) instanceof EclipseSeerStoneBlockEntity stone
            && stone.hasSight()?15:0;
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
                             Player player,InteractionHand hand,BlockHitResult hit){
        if(!(level.getBlockEntity(pos) instanceof EclipseSeerStoneBlockEntity stone))
            return InteractionResult.PASS;
        ItemStack held=player.getItemInHand(hand);
        if(hand!=InteractionHand.MAIN_HAND)return InteractionResult.PASS;
        if(level.isClientSide)return InteractionResult.SUCCESS;

        if(player.isShiftKeyDown() && held.is(Items.REDSTONE)){
            stone.toggleInverted();
            player.displayClientMessage(Component.literal(
                "Seer Stone detection inverted: "+stone.inverted()),true);
            return InteractionResult.CONSUME;
        }
        // Empty-hand sneaking returns exactly one stored real item, never a
        // duplicated client slot, prioritizing reversed rune/Focus order.
        if(player.isShiftKeyDown() && held.isEmpty()){
            for(int i=4;i>=0;i--){
                ItemStack old=stone.inventory().getStackInSlot(i);
                if(old.isEmpty())continue;
                stone.inventory().setStackInSlot(i,ItemStack.EMPTY);
                player.getInventory().placeItemBackInInventory(old.copy());
                return InteractionResult.CONSUME;
            }
            return InteractionResult.PASS;
        }
        if(!held.isEmpty()){
            int selected=-1;
            if(held.getItem() instanceof EclipseFocusItem)selected=0;
            else if(held.getItem() instanceof EclipseAuxFocusItem aux &&
                (aux.kind()==EclipseAuxFocusItem.Kind.MONSTER
                 || aux.kind()==EclipseAuxFocusItem.Kind.PLAYER
                 || aux.kind()==EclipseAuxFocusItem.Kind.CREATURE
                 || aux.kind()==EclipseAuxFocusItem.Kind.ITEM))selected=1;
            else if(held.getItem() instanceof ColoredRuneItem){
                for(int i=2;i<5;i++)
                    if(stone.inventory().getStackInSlot(i).isEmpty()){selected=i;break;}
            }
            if(selected<0 || !stone.inventory().getStackInSlot(selected).isEmpty())
                return InteractionResult.PASS;
            ItemStack inserted=held.copy();inserted.setCount(1);
            if(!stone.inventory().isItemValid(selected,inserted))return InteractionResult.FAIL;
            stone.inventory().setStackInSlot(selected,inserted);
            if(!player.getAbilities().instabuild)held.shrink(1);
            return InteractionResult.CONSUME;
        }
        player.displayClientMessage(Component.literal(
            "Seer Stone | Radius "+stone.range()+" | Sight "+
             stone.hasSight()+" | Inverted "+stone.inverted()+
             " | Rune code "+(stone.runeCode()!=0?"set":"none")),true);
        return InteractionResult.CONSUME;
    }
    @Override public void onRemove(BlockState old,Level level,BlockPos pos,
                                   BlockState replacement,boolean moving){
        if(!old.is(replacement.getBlock())
           && !level.isClientSide
           && level.getBlockEntity(pos) instanceof EclipseSeerStoneBlockEntity stone){
            for(int i=0;i<stone.inventory().getSlots();i++){
                ItemStack item=stone.inventory().getStackInSlot(i);
                if(!item.isEmpty())popResource(level,pos,item.copy());
            }
            level.updateNeighborsAt(pos,this);
        }
        super.onRemove(old,level,pos,replacement,moving);
    }
}
""")
patch("common/init/AMBlocks.java",
 '    RegistryObject<ObeliskBlock>            OBELISK                     = BLOCKS.register("obelisk",                     ObeliskBlock::new);',
 '    RegistryObject<ObeliskBlock>            OBELISK                     = BLOCKS.register("obelisk",                     ObeliskBlock::new);\n'
 '    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.seer.EclipseSeerStoneBlock> SEER_STONE = BLOCKS.register("seer_stone", com.github.minecraftschurlimods.arsmagicalegacy.common.block.seer.EclipseSeerStoneBlock::new);')
patch("common/init/AMItems.java",
 '    RegistryObject<BlockItem>                    OBELISK                          = registerBlockItem64(AMBlocks.OBELISK);',
 '    RegistryObject<BlockItem>                    OBELISK                          = registerBlockItem64(AMBlocks.OBELISK);\n'
 '    RegistryObject<BlockItem> SEER_STONE = registerBlockItem64(AMBlocks.SEER_STONE);')
patch("common/init/AMBlockEntities.java",
 '    RegistryObject<BlockEntityType<ObeliskBlockEntity>>           OBELISK                = BLOCK_ENTITY_TYPES.register("obelisk", () -> BlockEntityType.Builder.of(ObeliskBlockEntity::new, AMBlocks.OBELISK.get()).build(null));',
 '    RegistryObject<BlockEntityType<ObeliskBlockEntity>>           OBELISK                = BLOCK_ENTITY_TYPES.register("obelisk", () -> BlockEntityType.Builder.of(ObeliskBlockEntity::new, AMBlocks.OBELISK.get()).build(null));\n'
 '    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.seer.EclipseSeerStoneBlockEntity>> SEER_STONE = BLOCK_ENTITY_TYPES.register("seer_stone", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.seer.EclipseSeerStoneBlockEntity::new, AMBlocks.SEER_STONE.get()).build(null));')
patch("common/init/EclipseOriginalCreativeVisibility.java",
 '            event.accept(AMItems.ESSENCE_CONDUIT);',
 '            event.accept(AMItems.ESSENCE_CONDUIT);\n            event.accept(AMItems.SEER_STONE);')

# The original historical 1.7.x recipe is two rows: " E "/"SRS".
# Confirmed the exact pattern from BlocksCommonProxy; ingredient tags
# are adapted to 1.20.1 tags with no free output.
data=root/"src/main/generated/data/arsmagicalegacy/recipes/seer_stone.json"
if data.exists():raise RuntimeError("CP8 Seer Stone recipe exists")
data.parent.mkdir(parents=True,exist_ok=True)
data.write_text(json.dumps({
 "type":"minecraft:crafting_shaped","pattern":[" E ","SRS"],
 "key":{"E":{"item":"minecraft:ender_eye"},
        "S":{"item":"minecraft:stone"},
        "R":{"item":"minecraft:redstone"}},
 "result":{"item":"arsmagicalegacy:seer_stone"}
},indent=2)+"\n",encoding="utf-8")
assets=root/"src/main/resources/assets/arsmagicalegacy"
for path,body in {
 "blockstates/seer_stone.json":{"variants":{"":{"model":"arsmagicalegacy:block/seer_stone"}}},
 "models/block/seer_stone.json":{"parent":"minecraft:block/cube_all","textures":{"all":"minecraft:block/amethyst_block"}},
 "models/item/seer_stone.json":{"parent":"arsmagicalegacy:block/seer_stone"}
}.items():
 dest=assets/path;dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():raise RuntimeError("CP8 Seer resource collision "+path)
 dest.write_text(json.dumps(body,indent=2)+"\n",encoding="utf-8")
for loc,name in (("en_us","Seer Stone"),("de_de","Seherstein")):
 p=assets/"lang"/(loc+".json")
 d=json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
 d["block.arsmagicalegacy.seer_stone"]=name
 p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.159")!=1:
 raise RuntimeError("CP8 v1.60 requires v1.59")
props.write_text(s.replace("mod_version=1.5.0-restored.159",
                           "mod_version=1.5.0-restored.160"),encoding="utf-8")
print("CP8 v1.60 real Seer Stone, focus radius, target filter, rune access, LIGHT power and redstone source staged.")
