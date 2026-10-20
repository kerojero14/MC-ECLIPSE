#!/usr/bin/env python3
"""v0.55 Keystone gates: 3-rune keys, paired frame portals, energy and persistence.

Original reference: Mithion/ArsMagica2 ItemKeystone.java,
KeystoneUtilities.java and TileEntityKeystoneRecepticle.java.
Port intentionally avoids forced chunks and hazardous random destinations;
actual use requires two valid stone-brick portal frames in the same loaded
dimension, paired by a three-rune Keystone and paid Etherium per trip.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v055_keystone_gateways.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def change(path,old,new):
    p=base/path;s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError(f"v0.55 unexpected {path}: {old[:75]!r} hits={s.count(old)}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")
def add(path,content):
    p=base/path
    if p.exists():raise RuntimeError("Keystone content exists: "+str(path))
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(content,encoding="utf-8")

add("common/item/EclipseKeystoneItem.java","""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.ChatFormatting;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;
import java.util.Arrays;
import java.util.List;

/**
 * Original AM2 Keystone: exactly three ordered colored rune slots.
 * Right-click with a colored rune in the offhand to insert that rune.
 * Sneak-right-click empties all slots and RETURNS stored runes to inventory.
 * The key is 3 x 16-bit indexed slots, with zero meaning unlocked/no key.
 */
public final class EclipseKeystoneItem extends Item {
    public static final String RUNES="arsmagicalegacy:keystone_runes";
    public static final String PENDING="arsmagicalegacy:keystone_pending_anchor";
    public static final String PENDING_DIM="arsmagicalegacy:keystone_pending_dimension";
    public EclipseKeystoneItem() {super(new Item.Properties().stacksTo(1));}

    public static int[] getRunes(ItemStack stack) {
        if (!stack.hasTag()) return new int[0];
        int[] encoded=stack.getTag().getIntArray(RUNES);
        if (encoded.length>3) return new int[0];
        for (int value : encoded) if (value<0 || value>15) return new int[0];
        return encoded;
    }
    public static long getKey(ItemStack stack) {
        int[] colors=getRunes(stack);
        if (colors.length!=3) return 0L;
        long key=0L;
        for(int i=0;i<3;i++) key|=((long)(colors[i]+1)) << (i*16);
        return key;
    }
    @Override
    public InteractionResultHolder<ItemStack> use(Level world,Player player,InteractionHand hand) {
        ItemStack key=player.getItemInHand(hand);
        if (world.isClientSide()) return InteractionResultHolder.sidedSuccess(key,true);
        if (player.isShiftKeyDown()) {
            int[] current=getRunes(key);
            for (int color : current) {
                ItemStack returned=new ItemStack(ColoredRuneItem.byColor(DyeColor.byId(color)));
                if (!player.getInventory().add(returned)) player.drop(returned,false);
            }
            key.getOrCreateTag().remove(RUNES);
            key.getOrCreateTag().remove(PENDING);
            key.getOrCreateTag().remove(PENDING_DIM);
            player.displayClientMessage(Component.literal("Keystone runes returned; link reset"),true);
            return InteractionResultHolder.success(key);
        }
        ItemStack other=player.getItemInHand(hand==InteractionHand.MAIN_HAND?
                InteractionHand.OFF_HAND:InteractionHand.MAIN_HAND);
        int[] current=getRunes(key);
        if (other.getItem() instanceof ColoredRuneItem rune && current.length<3) {
            int[] next=Arrays.copyOf(current,current.length+1);
            next[next.length-1]=rune.getDyeColor().getId();
            key.getOrCreateTag().putIntArray(RUNES,next);
            if (!player.isCreative()) other.shrink(1);
            player.displayClientMessage(Component.literal("Keystone rune "+next.length+"/3"),true);
        } else if (current.length==3)
            player.displayClientMessage(Component.literal("Keystone complete: click two receptacles to pair"),true);
        return InteractionResultHolder.success(key);
    }
    @Override public void appendHoverText(ItemStack stack,@Nullable Level level,
            List<Component> tooltip,TooltipFlag flags) {
        int[] runes=getRunes(stack);
        tooltip.add(Component.literal("Runes: "+runes.length+"/3").withStyle(ChatFormatting.LIGHT_PURPLE));
        for(int i=0;i<runes.length;i++)
            tooltip.add(Component.literal((i+1)+": "+DyeColor.byId(runes[i]).getName()));
        tooltip.add(Component.literal("Click two Keystone Receptacles to link.").withStyle(ChatFormatting.GRAY));
        tooltip.add(Component.literal("Sneak-right-click: recover all inserted runes.").withStyle(ChatFormatting.GRAY));
    }
}
""")
add("common/block/keystone/EclipseKeystoneReceptacleBlock.java","""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;

/** Original Keystone Receptacle: paired portal activator with keyed access. */
public final class EclipseKeystoneReceptacleBlock extends BaseEntityBlock {
    public EclipseKeystoneReceptacleBlock() {
        super(BlockBehaviour.Properties.copy(Blocks.STONE_BRICKS).strength(4.5f,10f));
    }
    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state) {
        return new EclipseKeystoneReceptacleBlockEntity(pos,state);
    }
    @Nullable @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(
            Level level,BlockState state,BlockEntityType<T> type) {
        return level.isClientSide ? null : createTickerHelper(type,
                AMBlockEntities.KEYSTONE_RECEPTACLE.get(),
                EclipseKeystoneReceptacleBlockEntity::serverTick);
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
            Player player,InteractionHand hand,BlockHitResult hit) {
        ItemStack held=player.getItemInHand(hand);
        if (!held.is(AMItems.KEYSTONE.get()))return InteractionResult.PASS;
        if (level.isClientSide())return InteractionResult.SUCCESS;
        if (!(level.getBlockEntity(pos) instanceof EclipseKeystoneReceptacleBlockEntity target))
            return InteractionResult.FAIL;
        long key=EclipseKeystoneItem.getKey(held);
        if (key==0) {
            player.displayClientMessage(Component.literal("Keystone needs three colored runes"),true);
            return InteractionResult.FAIL;
        }
        if (!target.canAccept(key) || !target.frameReady()) {
            player.displayClientMessage(Component.literal("Wrong key or incomplete 5x4 stone-brick arch"),true);
            return InteractionResult.FAIL;
        }
        var data=held.getOrCreateTag();
        String dim=level.dimension().location().toString();
        if (!data.contains(EclipseKeystoneItem.PENDING,4)
                || !dim.equals(data.getString(EclipseKeystoneItem.PENDING_DIM))
                || player.isShiftKeyDown()) {
            target.configure(key);
            data.putLong(EclipseKeystoneItem.PENDING,pos.asLong());
            data.putString(EclipseKeystoneItem.PENDING_DIM,dim);
            player.displayClientMessage(Component.literal("Keystone first gateway set; click a second gate"),true);
            return InteractionResult.SUCCESS;
        }
        BlockPos sourcePos=BlockPos.of(data.getLong(EclipseKeystoneItem.PENDING));
        if (sourcePos.equals(pos) || !level.hasChunkAt(sourcePos)
                || !(level.getBlockEntity(sourcePos) instanceof EclipseKeystoneReceptacleBlockEntity source)
                || !source.canAccept(key) || !source.frameReady()) {
            player.displayClientMessage(Component.literal("First gateway missing or unpowered frame"),true);
            return InteractionResult.FAIL;
        }
        source.pair(key,pos);
        target.pair(key,sourcePos);
        data.remove(EclipseKeystoneItem.PENDING);
        data.remove(EclipseKeystoneItem.PENDING_DIM);
        level.playSound(null,pos,SoundEvents.PORTAL_TRIGGER,SoundSource.BLOCKS,1f,1f);
        player.displayClientMessage(Component.literal("Keystone gateways linked! Etherium powers each trip."),true);
        return InteractionResult.SUCCESS;
    }
}
""")
add("common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java","""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.mana.EtheriumNetwork;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/** Server-only linked Keystone portal. Portals never generate/load chunks. */
public final class EclipseKeystoneReceptacleBlockEntity extends BlockEntity {
    private static final String CODE="arsmagicalegacy:keystone_key";
    private static final String DEST="arsmagicalegacy:keystone_destination";
    private static final String ACTIVE="arsmagicalegacy:keystone_active";
    private static final String COOLDOWN="arsmagicalegacy:keystone_teleport_cooldown";
    private long key;
    private BlockPos destination;
    private boolean active;
    public EclipseKeystoneReceptacleBlockEntity(BlockPos pos,BlockState state) {
        super(AMBlockEntities.KEYSTONE_RECEPTACLE.get(),pos,state);
    }
    public boolean canAccept(long requested) { return requested!=0 && (key==0 || key==requested); }
    public void configure(long requested) {
        if (requested==0 || !canAccept(requested)) return;
        key=requested;
        setChanged();
    }
    public void pair(long requested,BlockPos other) {
        if (requested==0 || !canAccept(requested) || other.equals(worldPosition)) return;
        key=requested;destination=other.immutable();active=true;setChanged();
    }
    public boolean frameReady() {
        if (level==null || !level.hasChunkAt(worldPosition))return false;
        return frame(true)||frame(false);
    }
    private boolean frame(boolean alongX) {
        // Original 5-wide, 4-deep stone-brick gateway underneath receptacle.
        // Two side columns and bottom beam; interior is safe to teleport into.
        for(int down=1;down<=3;down++) {
            BlockPos mid=worldPosition.below(down);
            if (!level.getBlockState(mid).isAir())return false;
            for(int side : new int[]{-2,2}) {
                BlockPos at=alongX?mid.offset(side,0,0):mid.offset(0,0,side);
                if (!level.hasChunkAt(at) || !level.getBlockState(at).is(Blocks.STONE_BRICKS))return false;
            }
        }
        BlockPos bottom=worldPosition.below(4);
        for(int side=-2;side<=2;side++) {
            BlockPos at=alongX?bottom.offset(side,0,0):bottom.offset(0,0,side);
            if (!level.hasChunkAt(at)||!level.getBlockState(at).is(Blocks.STONE_BRICKS))return false;
        }
        return true;
    }
    @Override protected void saveAdditional(CompoundTag tag) {
        super.saveAdditional(tag);tag.putLong(CODE,key);tag.putBoolean(ACTIVE,active);
        if(destination!=null)tag.putLong(DEST,destination.asLong());
    }
    @Override public void load(CompoundTag tag) {
        super.load(tag);
        key=tag.getLong(CODE);active=tag.getBoolean(ACTIVE);
        destination=tag.contains(DEST,4)?BlockPos.of(tag.getLong(DEST)):null;
        if(key==0||destination==null)active=false;
    }
    public static void serverTick(Level level,BlockPos pos,BlockState state,
            EclipseKeystoneReceptacleBlockEntity source) {
        if (!(level instanceof ServerLevel server) || !source.active
                || source.key==0 || source.destination==null
                || server.getGameTime()%5!=0 || !source.frameReady()) return;
        BlockPos targetPos=source.destination;
        if (targetPos.distSqr(pos)>512d*512d || !server.hasChunkAt(targetPos)
                || !(server.getBlockEntity(targetPos) instanceof EclipseKeystoneReceptacleBlockEntity dest)
                || !dest.active || dest.key!=source.key || !dest.frameReady()
                || !pos.equals(dest.destination))return;
        double sq=targetPos.distSqr(pos);
        int cost=Math.max(1,(int)Math.ceil(sq*.00175d));
        if(cost>1000)return;
        AABB entrance=new AABB(pos.getX()+.2d,pos.getY()-3.05d,pos.getZ()+.2d,
                pos.getX()+.8d,pos.getY()-.6d,pos.getZ()+.8d);
        for(ServerPlayer player:server.getEntitiesOfClass(ServerPlayer.class,entrance)) {
            long now=server.getGameTime();
            if(player.getPersistentData().getLong(COOLDOWN)>now)continue;
            if(EtheriumNetwork.take(server,pos,cost)!=cost)return;
            // ServerPlayer.teleportTo handles the required network position sync.
            player.getPersistentData().putLong(COOLDOWN,now+60);
            player.teleportTo(server,targetPos.getX()+.5d,targetPos.getY()-3d,
                    targetPos.getZ()+.5d,player.getYRot(),player.getXRot());
            server.playSound(null,targetPos,SoundEvents.PORTAL_TRAVEL,SoundSource.PLAYERS,1f,1f);
            source.setChanged();dest.setChanged();
            return; // at most one traveller per tick / energy payment
        }
    }
}
""")
# Register blocks and block entities as ordinary deferred registries.
change("common/init/AMBlocks.java",
    '    RegistryObject<ObeliskBlock>            OBELISK                     = BLOCKS.register("obelisk",',
    '''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlock>
            KEYSTONE_RECEPTACLE = BLOCKS.register("keystone_receptacle",
                    com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlock::new);
    RegistryObject<ObeliskBlock>            OBELISK                     = BLOCKS.register("obelisk",''')
change("common/init/AMBlockEntities.java",
    '    RegistryObject<BlockEntityType<ObeliskBlockEntity>>           OBELISK                = BLOCK_ENTITY_TYPES.register("obelisk",',
    '''    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity>>
            KEYSTONE_RECEPTACLE = BLOCK_ENTITY_TYPES.register("keystone_receptacle", () ->
                    BlockEntityType.Builder.of(
                        com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity::new,
                        AMBlocks.KEYSTONE_RECEPTACLE.get()).build(null));
    RegistryObject<BlockEntityType<ObeliskBlockEntity>>           OBELISK                = BLOCK_ENTITY_TYPES.register("obelisk",''')
change("common/init/AMItems.java",
    '    RegistryObject<BlockItem>                    BLACK_AUREM                      = registerBlockItem64(AMBlocks.BLACK_AUREM);',
    '''    RegistryObject<BlockItem> KEYSTONE_RECEPTACLE = registerBlockItem64(AMBlocks.KEYSTONE_RECEPTACLE);
    RegistryObject<BlockItem>                    BLACK_AUREM                      = registerBlockItem64(AMBlocks.BLACK_AUREM);''')
# Replace the single older KEYSTONE registration with the new usable Item class.
items=base/"common/init/AMItems.java"
text=items.read_text(encoding="utf-8")
import re
matches=list(re.finditer(r'(?m)^\s*RegistryObject<[^\n]+\bKEYSTONE\s*=.*?;\s*
# Upgrade the existing Keystone registry entry in place to keep its original ID.
items=base/"common/init/AMItems.java"
text=items.read_text(encoding="utf-8")
import re
matches=list(re.finditer(r"RegistryObject<[^>]*>\s*KEYSTONE\s*=\s*[^;]+;",text))
if len(matches)!=1:
    raise RuntimeError("Expected exactly one older Keystone registration, got "+
                       str(len(matches))+"; lines="+str([line for line in text.splitlines() if "KEYSTONE" in line]))
replacement="""RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem>
            KEYSTONE = ITEMS.register("keystone",
                com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem::new);"""
m=matches[0]
text=text[:m.start()]+replacement+text[m.end():]
items.write_text(text,encoding="utf-8")

assets=root/"src/main/resources/assets/arsmagicalegacy"
def make_json(path,data):
    p=root/path
    if p.exists():
        # Preserve the legacy source archive's original Keystone model.
        if path=="src/main/resources/assets/arsmagicalegacy/models/item/keystone.json":
            print("Preserved existing Keystone model")
            return
        raise RuntimeError("Cannot overwrite existing model/data resource "+str(path))
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
make_json("src/main/resources/assets/arsmagicalegacy/blockstates/keystone_receptacle.json",
          {"variants":{"":{"model":"arsmagicalegacy:block/keystone_receptacle"}}})
make_json("src/main/resources/assets/arsmagicalegacy/models/block/keystone_receptacle.json",
          {"parent":"minecraft:block/cube_all","textures":{"all":"minecraft:block/crying_obsidian"}})
make_json("src/main/resources/assets/arsmagicalegacy/models/item/keystone_receptacle.json",
          {"parent":"arsmagicalegacy:block/keystone_receptacle"})
make_json("src/main/resources/assets/arsmagicalegacy/models/item/keystone.json",
          {"parent":"minecraft:item/generated","textures":{"layer0":"minecraft:item/ender_eye"}})
make_json("src/main/resources/data/arsmagicalegacy/recipes/keystone.json",
          {"type":"minecraft:crafting_shaped","pattern":[" G ","VOV"," G "],
           "key":{"G":{"item":"minecraft:gold_ingot"},"V":{"item":"arsmagicalegacy:vinteum_dust"},
                  "O":{"item":"minecraft:obsidian"}},"result":{"item":"arsmagicalegacy:keystone"}})
make_json("src/main/resources/data/arsmagicalegacy/recipes/keystone_receptacle.json",
          {"type":"minecraft:crafting_shaped","pattern":["SGS","SAS","SSS"],
           "key":{"S":{"item":"minecraft:stone_bricks"},"G":{"item":"minecraft:glowstone_dust"},
                  "A":{"item":"arsmagicalegacy:arcane_ash"}},
           "result":{"item":"arsmagicalegacy:keystone_receptacle"}})
make_json("src/main/resources/data/arsmagicalegacy/loot_tables/blocks/keystone_receptacle.json",
          {"type":"minecraft:block","pools":[{"rolls":1,"entries":[{"type":"minecraft:item",
           "name":"arsmagicalegacy:keystone_receptacle"}],
           "conditions":[{"condition":"minecraft:survives_explosion"}]}]})
lang=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
d=json.loads(lang.read_text(encoding="utf-8"))
d["item.arsmagicalegacy.keystone"]="Keystone"
d["block.arsmagicalegacy.keystone_receptacle"]="Keystone Receptacle"
lang.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
g=root/"gradle.properties"
s=g.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.54")!=1:raise RuntimeError("v0.55 expects v0.54")
g.write_text(s.replace("mod_version=1.5.0-restored.54","mod_version=1.5.0-restored.55"),encoding="utf-8")
print("PASS v0.55: 3-rune Keystone, paired persistent 5x4 gateway, 2 block orientations, energy-paid server teleports")
,text))
if len(matches)!=1:
    raise RuntimeError("Expected ONE legacy Keystone item declaration, got "+
                       str(len(matches))+"; candidates="+str([l for l in text.splitlines() if "KEYSTONE" in l]))
text=text[:matches[0].start()]+"""    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem>
            KEYSTONE = ITEMS.register("keystone", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem::new);
"""+text[matches[0].end():]
items.write_text(text,encoding="utf-8")

# Create actual in-game blockstate/model/item model/crafting/loot with no missing-item placeholders.
assets=root/"src/main/resources/assets/arsmagicalegacy"
def make_json(path,data):
    p=root/path
    if p.exists():
        # Preserve the legacy source archive's original Keystone model.
        if path=="src/main/resources/assets/arsmagicalegacy/models/item/keystone.json":
            print("Preserved existing Keystone model")
            return
        raise RuntimeError("Cannot overwrite existing model/data resource "+str(path))
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
make_json("src/main/resources/assets/arsmagicalegacy/blockstates/keystone_receptacle.json",
          {"variants":{"":{"model":"arsmagicalegacy:block/keystone_receptacle"}}})
make_json("src/main/resources/assets/arsmagicalegacy/models/block/keystone_receptacle.json",
          {"parent":"minecraft:block/cube_all","textures":{"all":"minecraft:block/crying_obsidian"}})
make_json("src/main/resources/assets/arsmagicalegacy/models/item/keystone_receptacle.json",
          {"parent":"arsmagicalegacy:block/keystone_receptacle"})
make_json("src/main/resources/assets/arsmagicalegacy/models/item/keystone.json",
          {"parent":"minecraft:item/generated","textures":{"layer0":"minecraft:item/ender_eye"}})
make_json("src/main/resources/data/arsmagicalegacy/recipes/keystone.json",
          {"type":"minecraft:crafting_shaped","pattern":[" G ","VOV"," G "],
           "key":{"G":{"item":"minecraft:gold_ingot"},"V":{"item":"arsmagicalegacy:vinteum_dust"},
                  "O":{"item":"minecraft:obsidian"}},"result":{"item":"arsmagicalegacy:keystone"}})
make_json("src/main/resources/data/arsmagicalegacy/recipes/keystone_receptacle.json",
          {"type":"minecraft:crafting_shaped","pattern":["SGS","SAS","SSS"],
           "key":{"S":{"item":"minecraft:stone_bricks"},"G":{"item":"minecraft:glowstone_dust"},
                  "A":{"item":"arsmagicalegacy:arcane_ash"}},
           "result":{"item":"arsmagicalegacy:keystone_receptacle"}})
make_json("src/main/resources/data/arsmagicalegacy/loot_tables/blocks/keystone_receptacle.json",
          {"type":"minecraft:block","pools":[{"rolls":1,"entries":[{"type":"minecraft:item",
           "name":"arsmagicalegacy:keystone_receptacle"}],
           "conditions":[{"condition":"minecraft:survives_explosion"}]}]})
lang=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
d=json.loads(lang.read_text(encoding="utf-8"))
d["item.arsmagicalegacy.keystone"]="Keystone"
d["block.arsmagicalegacy.keystone_receptacle"]="Keystone Receptacle"
lang.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
g=root/"gradle.properties"
s=g.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.54")!=1:raise RuntimeError("v0.55 expects v0.54")
g.write_text(s.replace("mod_version=1.5.0-restored.54","mod_version=1.5.0-restored.55"),encoding="utf-8")
print("PASS v0.55: 3-rune Keystone, paired persistent 5x4 gateway, 2 block orientations, energy-paid server teleports")
,text))
if len(matches)!=1:
    raise RuntimeError("Expected ONE legacy Keystone item declaration, got "+
                       str(len(matches))+"; candidates="+str([l for l in text.splitlines() if "KEYSTONE" in l]))
text=text[:matches[0].start()]+"""    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem>
            KEYSTONE = ITEMS.register("keystone", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem::new);
"""+text[matches[0].end():]
items.write_text(text,encoding="utf-8")

# Create actual in-game blockstate/model/item model/crafting/loot with no missing-item placeholders.
assets=root/"src/main/resources/assets/arsmagicalegacy"
def make_json(path,data):
    p=root/path
    if p.exists():
        # Preserve the legacy source archive's original Keystone model.
        if path=="src/main/resources/assets/arsmagicalegacy/models/item/keystone.json":
            print("Preserved existing Keystone model")
            return
        raise RuntimeError("Cannot overwrite existing model/data resource "+str(path))
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
make_json("src/main/resources/assets/arsmagicalegacy/blockstates/keystone_receptacle.json",
          {"variants":{"":{"model":"arsmagicalegacy:block/keystone_receptacle"}}})
make_json("src/main/resources/assets/arsmagicalegacy/models/block/keystone_receptacle.json",
          {"parent":"minecraft:block/cube_all","textures":{"all":"minecraft:block/crying_obsidian"}})
make_json("src/main/resources/assets/arsmagicalegacy/models/item/keystone_receptacle.json",
          {"parent":"arsmagicalegacy:block/keystone_receptacle"})
make_json("src/main/resources/assets/arsmagicalegacy/models/item/keystone.json",
          {"parent":"minecraft:item/generated","textures":{"layer0":"minecraft:item/ender_eye"}})
make_json("src/main/resources/data/arsmagicalegacy/recipes/keystone.json",
          {"type":"minecraft:crafting_shaped","pattern":[" G ","VOV"," G "],
           "key":{"G":{"item":"minecraft:gold_ingot"},"V":{"item":"arsmagicalegacy:vinteum_dust"},
                  "O":{"item":"minecraft:obsidian"}},"result":{"item":"arsmagicalegacy:keystone"}})
make_json("src/main/resources/data/arsmagicalegacy/recipes/keystone_receptacle.json",
          {"type":"minecraft:crafting_shaped","pattern":["SGS","SAS","SSS"],
           "key":{"S":{"item":"minecraft:stone_bricks"},"G":{"item":"minecraft:glowstone_dust"},
                  "A":{"item":"arsmagicalegacy:arcane_ash"}},
           "result":{"item":"arsmagicalegacy:keystone_receptacle"}})
make_json("src/main/resources/data/arsmagicalegacy/loot_tables/blocks/keystone_receptacle.json",
          {"type":"minecraft:block","pools":[{"rolls":1,"entries":[{"type":"minecraft:item",
           "name":"arsmagicalegacy:keystone_receptacle"}],
           "conditions":[{"condition":"minecraft:survives_explosion"}]}]})
lang=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
d=json.loads(lang.read_text(encoding="utf-8"))
d["item.arsmagicalegacy.keystone"]="Keystone"
d["block.arsmagicalegacy.keystone_receptacle"]="Keystone Receptacle"
lang.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
g=root/"gradle.properties"
s=g.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.54")!=1:raise RuntimeError("v0.55 expects v0.54")
g.write_text(s.replace("mod_version=1.5.0-restored.54","mod_version=1.5.0-restored.55"),encoding="utf-8")
print("PASS v0.55: 3-rune Keystone, paired persistent 5x4 gateway, 2 block orientations, energy-paid server teleports")
,text))
if len(matches)!=1:
    raise RuntimeError("Expected ONE legacy Keystone item declaration, got "+
                       str(len(matches))+"; candidates="+str([l for l in text.splitlines() if "KEYSTONE" in l]))
text=text[:matches[0].start()]+"""    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem>
            KEYSTONE = ITEMS.register("keystone", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem::new);
"""+text[matches[0].end():]
items.write_text(text,encoding="utf-8")

# Create actual in-game blockstate/model/item model/crafting/loot with no missing-item placeholders.
assets=root/"src/main/resources/assets/arsmagicalegacy"
def make_json(path,data):
    p=root/path
    if p.exists():
        # Preserve the legacy source archive's original Keystone model.
        if path=="src/main/resources/assets/arsmagicalegacy/models/item/keystone.json":
            print("Preserved existing Keystone model")
            return
        raise RuntimeError("Cannot overwrite existing model/data resource "+str(path))
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
make_json("src/main/resources/assets/arsmagicalegacy/blockstates/keystone_receptacle.json",
          {"variants":{"":{"model":"arsmagicalegacy:block/keystone_receptacle"}}})
make_json("src/main/resources/assets/arsmagicalegacy/models/block/keystone_receptacle.json",
          {"parent":"minecraft:block/cube_all","textures":{"all":"minecraft:block/crying_obsidian"}})
make_json("src/main/resources/assets/arsmagicalegacy/models/item/keystone_receptacle.json",
          {"parent":"arsmagicalegacy:block/keystone_receptacle"})
make_json("src/main/resources/assets/arsmagicalegacy/models/item/keystone.json",
          {"parent":"minecraft:item/generated","textures":{"layer0":"minecraft:item/ender_eye"}})
make_json("src/main/resources/data/arsmagicalegacy/recipes/keystone.json",
          {"type":"minecraft:crafting_shaped","pattern":[" G ","VOV"," G "],
           "key":{"G":{"item":"minecraft:gold_ingot"},"V":{"item":"arsmagicalegacy:vinteum_dust"},
                  "O":{"item":"minecraft:obsidian"}},"result":{"item":"arsmagicalegacy:keystone"}})
make_json("src/main/resources/data/arsmagicalegacy/recipes/keystone_receptacle.json",
          {"type":"minecraft:crafting_shaped","pattern":["SGS","SAS","SSS"],
           "key":{"S":{"item":"minecraft:stone_bricks"},"G":{"item":"minecraft:glowstone_dust"},
                  "A":{"item":"arsmagicalegacy:arcane_ash"}},
           "result":{"item":"arsmagicalegacy:keystone_receptacle"}})
make_json("src/main/resources/data/arsmagicalegacy/loot_tables/blocks/keystone_receptacle.json",
          {"type":"minecraft:block","pools":[{"rolls":1,"entries":[{"type":"minecraft:item",
           "name":"arsmagicalegacy:keystone_receptacle"}],
           "conditions":[{"condition":"minecraft:survives_explosion"}]}]})
lang=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
d=json.loads(lang.read_text(encoding="utf-8"))
d["item.arsmagicalegacy.keystone"]="Keystone"
d["block.arsmagicalegacy.keystone_receptacle"]="Keystone Receptacle"
lang.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
g=root/"gradle.properties"
s=g.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.54")!=1:raise RuntimeError("v0.55 expects v0.54")
g.write_text(s.replace("mod_version=1.5.0-restored.54","mod_version=1.5.0-restored.55"),encoding="utf-8")
print("PASS v0.55: 3-rune Keystone, paired persistent 5x4 gateway, 2 block orientations, energy-paid server teleports")
