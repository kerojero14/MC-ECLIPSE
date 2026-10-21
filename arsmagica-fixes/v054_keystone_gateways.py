#!/usr/bin/env python3
"""v0.54: server-owned Keystone rune keys and multiblock gateway receptacles.
Historic reference: Mithion/ArsMagica2 ItemKeystone, BlockKeystoneReceptacle,
TileEntityKeystoneRecepticle, KeystoneUtilities. This first complete usable
same-dimension gateway includes rune keying, structure checks, etherium,
destination selection, persistence and teleport anti-loop. Cross-dimensional
routing and the original graphical rune editor are not yet implemented.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v054_keystone_gateways.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def change(path,old,new):
 p=base/path;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError(f"v0.54 anchor {path}: {old[:65]!r}, count={s.count(old)}")
 p.write_text(s.replace(old,new,1),encoding="utf-8")
def java(path,code):
 p=base/path
 if p.exists():raise RuntimeError(f"Already exists: {path}")
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(code,encoding="utf-8")
java("common/item/EclipseKeystoneItem.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Three ordered rune slots, retained on item NBT and recoverable after reload.
 * Sneak-right-click reads the first three colored runes in player inventory.
 * No runes are consumed or copied; the key is a combination identifier.
 */
public final class EclipseKeystoneItem extends Item {
    public static final String KEY="arsmagicalegacy:keystone_runes";
    public EclipseKeystoneItem() {super(new Item.Properties().stacksTo(1));}
    public static long getKey(ItemStack stack) {
        if (!stack.hasTag() || !stack.getTag().contains(KEY,11)) return 0L;
        int[] colors=stack.getTag().getIntArray(KEY);
        if (colors.length!=3) return 0L;
        long result=0L;
        for (int i=0;i<3;i++){
            if (colors[i]<0 || colors[i]>15) return 0L;
            result |= ((long)(colors[i]+1)) << (i*16);
        }
        return result;
    }
    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player,
                                                               InteractionHand hand) {
        ItemStack stack=player.getItemInHand(hand);
        if (!player.isShiftKeyDown())return InteractionResultHolder.pass(stack);
        if (!level.isClientSide()) {
            int[] colors=new int[3];
            int found=0;
            for(int i=0;i<player.getInventory().getContainerSize() && found<3;i++) {
                ItemStack rune=player.getInventory().getItem(i);
                if(rune.getItem() instanceof ColoredRuneItem color)
                    colors[found++]=color.getDyeColor().getId();
            }
            if(found!=3) {
                player.displayClientMessage(Component.literal(
                    "Keystone: three colored runes are required in inventory"),true);
                return InteractionResultHolder.fail(stack);
            }
            stack.getOrCreateTag().putIntArray(KEY,colors);
            player.displayClientMessage(Component.literal("Keystone programmed: "
                    +colors[0]+" / "+colors[1]+" / "+colors[2]),true);
        }
        return InteractionResultHolder.sidedSuccess(stack,level.isClientSide());
    }
}
""")
java("common/block/keystone/EclipseKeystoneReceptacleBlock.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.level.block.Blocks;
import org.jetbrains.annotations.Nullable;

/** Keystone gate controller: stone-brick frame, exact rune key and Etherium. */
public final class EclipseKeystoneReceptacleBlock extends BaseEntityBlock {
    public EclipseKeystoneReceptacleBlock() {
        super(BlockBehaviour.Properties.copy(Blocks.STONE_BRICKS).strength(4.5f,10f));
    }
    @Override public RenderShape getRenderShape(BlockState state) {return RenderShape.MODEL;}
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state) {
        return new EclipseKeystoneReceptacleBlockEntity(pos,state);
    }
    @Nullable @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(
            Level level, BlockState state, BlockEntityType<T> type) {
        if (level.isClientSide() || type!=AMBlockEntities.KEYSTONE_RECEPTACLE.get())
            return null;
        return (world,pos,block,entity) -> {
            if(entity instanceof EclipseKeystoneReceptacleBlockEntity gate)
                EclipseKeystoneReceptacleBlockEntity.serverTick((ServerLevel)world,pos,gate);
        };
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
                                           Player player,InteractionHand hand,BlockHitResult hit) {
        if(level.isClientSide())return InteractionResult.SUCCESS;
        if(!(level.getBlockEntity(pos) instanceof EclipseKeystoneReceptacleBlockEntity gate))
            return InteractionResult.FAIL;
        if(gate.isActive()) {
            gate.deactivate();
            player.displayClientMessage(Component.literal("Keystone gateway closed"),true);
            return InteractionResult.CONSUME;
        }
        ItemStack stack=player.getItemInHand(hand);
        long key=stack.getItem() instanceof EclipseKeystoneItem
                ? EclipseKeystoneItem.getKey(stack) : 0L;
        if(!gate.activate((ServerLevel)level,key)) {
            player.displayClientMessage(Component.literal(
                "Gateway needs its 5x5 stone-brick frame and Etherium power"),true);
            return InteractionResult.FAIL;
        }
        player.displayClientMessage(Component.literal("Keystone gateway activated"),true);
        return InteractionResult.CONSUME;
    }
}
""")
java("common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.mana.EtheriumNetwork;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import java.util.List;

/** Server-only gateway with persisted 3-rune code, structure and no teleport loops.
 * Destination is a matching loaded gate in the same dimension within 32 blocks.
 * Neither scanning nor teleport loads chunks or creates blocks.
 */
public final class EclipseKeystoneReceptacleBlockEntity extends BlockEntity {
    private static final String ACTIVE="arsmagicalegacy:gateway_active";
    private static final String RUNES="arsmagicalegacy:gateway_code";
    private static final int ACTIVATE_ETHERIUM=150;
    private static final int TELEPORT_ETHERIUM=40;
    private long code;
    private boolean active;
    private int cooldown;
    public EclipseKeystoneReceptacleBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.KEYSTONE_RECEPTACLE.get(),pos,state);
    }
    public boolean isActive(){return active;}
    @Override public void load(CompoundTag data){
        super.load(data);
        active=data.getBoolean(ACTIVE);
        code=data.getLong(RUNES);
        cooldown=0;
    }
    @Override protected void saveAdditional(CompoundTag data){
        super.saveAdditional(data);
        data.putBoolean(ACTIVE,active);
        data.putLong(RUNES,code);
    }
    public void deactivate(){active=false;setChanged();}
    public boolean activate(ServerLevel level,long key){
        if(active || !validFrame(level,worldPosition))return false;
        if(EtheriumNetwork.take(level,worldPosition,ACTIVATE_ETHERIUM)!=ACTIVATE_ETHERIUM)
            return false;
        code=key;
        active=true;
        cooldown=30;
        setChanged();
        return true;
    }
    /** Original vertical gate layout: controller above a four-block-tall
     *  five-wide stonebrick frame, air in its 3x3 interior.
     *  The orthogonal orientation is also accepted.
     */
    public static boolean validFrame(ServerLevel level,BlockPos pos){
        return frame(level,pos,true) || frame(level,pos,false);
    }
    private static boolean frame(ServerLevel level,BlockPos pos,boolean xAxis){
        for(int y=-4;y<=0;y++){
            for(int h=-2;h<=2;h++){
                BlockPos at=pos.offset(xAxis?h:0,y,xAxis?0:h);
                if(!level.hasChunkAt(at))return false;
                if(y==0 && h==0) {
                    if(!level.getBlockState(at).is(AMBlocks.KEYSTONE_RECEPTACLE.get()))return false;
                } else if(y==-4 || h==-2 || h==2){
                    if(!level.getBlockState(at).is(Blocks.STONE_BRICKS))return false;
                } else if(y<0 && !level.getBlockState(at).isAir())return false;
            }
        }
        return true;
    }
    public static void serverTick(ServerLevel level,BlockPos pos,
                                  EclipseKeystoneReceptacleBlockEntity gate){
        if(gate.cooldown>0)gate.cooldown--;
        if(!gate.active || level.getGameTime()%10!=0)return;
        if(!validFrame(level,pos)){gate.deactivate();return;}
        if(gate.cooldown>0)return;
        // Portal area: 3 blocks tall, centered below the controller.
        AABB corridor=new AABB(pos.getX()+.20d,pos.getY()-3d,pos.getZ()+.20d,
                pos.getX()+.80d,pos.getY(),pos.getZ()+.80d);
        List<LivingEntity> occupants=level.getEntitiesOfClass(LivingEntity.class,corridor,
                entity -> entity.isAlive() && !entity.isSpectator());
        if(occupants.size()!=1)return;
        BlockPos destination=findDestination(level,pos,gate.code);
        if(destination==null)return;
        if(!(level.getBlockEntity(destination) instanceof EclipseKeystoneReceptacleBlockEntity other)
                || !other.active)return;
        LivingEntity entity=occupants.get(0);
        Vec3 exit=new Vec3(destination.getX()+.5d,destination.getY()-3d,
                destination.getZ()+.5d);
        if(!level.noCollision(entity,entity.getBoundingBox().move(exit.subtract(entity.position()))))
            return;
        if(EtheriumNetwork.take(level,pos,TELEPORT_ETHERIUM)!=TELEPORT_ETHERIUM)
            return;
        gate.cooldown=80;
        other.cooldown=80;
        entity.teleportTo(exit.x,exit.y,exit.z);
        gate.deactivate();
        other.deactivate();
    }
    private static BlockPos findDestination(ServerLevel level,BlockPos origin,long code){
        // Bound loaded-chunk scan; never force-load a destination or teleport
        // outside the current server level without synchronizing the player.
        for(BlockPos.MutableBlockPos mutable:BlockPos.betweenClosed(
                origin.offset(-32,-8,-32),origin.offset(32,8,32))){
            if(mutable.equals(origin) || !level.hasChunkAt(mutable))continue;
            if(!level.getBlockState(mutable).is(AMBlocks.KEYSTONE_RECEPTACLE.get()))continue;
            BlockPos at=mutable.immutable();
            if(level.getBlockEntity(at) instanceof EclipseKeystoneReceptacleBlockEntity gate
                    && gate.active && gate.code==code && validFrame(level,at))
                return at;
        }
        return null;
    }
}
""")
change("common/init/AMBlocks.java",
'    RegistryObject<Block>                   MAGIC_WALL                  = BLOCKS.register("magic_wall",',
'    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlock> KEYSTONE_RECEPTACLE = BLOCKS.register("keystone_receptacle", com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlock::new);\n    RegistryObject<Block>                   MAGIC_WALL                  = BLOCKS.register("magic_wall",')
change("common/init/AMItems.java",
'    RegistryObject<BlockItem>                    MAGIC_WALL                       = registerBlockItem64(AMBlocks.MAGIC_WALL);',
'    RegistryObject<BlockItem>                    KEYSTONE_RECEPTACLE             = registerBlockItem64(AMBlocks.KEYSTONE_RECEPTACLE);\n    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem> KEYSTONE_RUNE_KEY = ITEMS.register("keystone_rune_key", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem::new);\n    RegistryObject<BlockItem>                    MAGIC_WALL                       = registerBlockItem64(AMBlocks.MAGIC_WALL);')
change("common/init/AMBlockEntities.java",
'    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE',
'    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity>> KEYSTONE_RECEPTACLE = BLOCK_ENTITY_TYPES.register("keystone_receptacle", () -> BlockEntityType.Builder.of(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity::new, AMBlocks.KEYSTONE_RECEPTACLE.get()).build(null));\n    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE')
assets=root/"src/main/resources/assets/arsmagicalegacy/models"
(assets/"item").mkdir(parents=True,exist_ok=True)
(assets/"block").mkdir(parents=True,exist_ok=True)
(assets/"item/keystone_rune_key.json").write_text(json.dumps({"parent":"minecraft:item/generated","textures":{"layer0":"minecraft:item/ender_eye"}},indent=2)+"\n")
(assets/"block/keystone_receptacle.json").write_text(json.dumps({"parent":"minecraft:block/cube_all","textures":{"all":"minecraft:block/chiseled_stone_bricks"}},indent=2)+"\n")
(assets/"item/keystone_receptacle.json").write_text(json.dumps({"parent":"arsmagicalegacy:block/keystone_receptacle"},indent=2)+"\n")
states=root/"src/main/resources/assets/arsmagicalegacy/blockstates"
states.mkdir(parents=True,exist_ok=True)
(states/"keystone_receptacle.json").write_text(json.dumps({"variants":{"":{"model":"arsmagicalegacy:block/keystone_receptacle"}}},indent=2)+"\n")
recipes=root/"src/main/resources/data/arsmagicalegacy/recipes"
recipes.mkdir(parents=True,exist_ok=True)
(recipes/"keystone.json").write_text(json.dumps({"type":"minecraft:crafting_shaped","pattern":[" E ","RDR"," S "],"key":{"E":{"item":"minecraft:ender_pearl"},"R":{"item":"arsmagicalegacy:blank_rune"},"D":{"item":"minecraft:diamond"},"S":{"item":"minecraft:stone_bricks"}},"result":{"item":"arsmagicalegacy:keystone_rune_key"}},indent=2)+"\n")
(recipes/"keystone_receptacle.json").write_text(json.dumps({"type":"minecraft:crafting_shaped","pattern":["SSS","SKS","SSS"],"key":{"S":{"item":"minecraft:stone_bricks"},"K":{"item":"arsmagicalegacy:keystone_rune_key"}},"result":{"item":"arsmagicalegacy:keystone_receptacle"}},indent=2)+"\n")
loot=root/"src/main/resources/data/arsmagicalegacy/loot_tables/blocks"
loot.mkdir(parents=True,exist_ok=True)
(loot/"keystone_receptacle.json").write_text(json.dumps({"type":"minecraft:block","pools":[{"rolls":1,"entries":[{"type":"minecraft:item","name":"arsmagicalegacy:keystone_receptacle"}],"conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.53")!=1:raise RuntimeError("v0.54 requires v0.53")
props.write_text(s.replace("mod_version=1.5.0-restored.53","mod_version=1.5.0-restored.54"),encoding="utf-8")
print("PASS v0.54: 3-rune Keystone, persisted powered matching multiblock gateways, cooldown and recipes")
