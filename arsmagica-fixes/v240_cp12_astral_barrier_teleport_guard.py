#!/usr/bin/env python3
"""CP12 v2.40 - Astral Barrier port from user's 1.10.2 original JAR.
Original am2.blocks.tileentity.TileEntityAstralBarrier:
4 inventory slots (Focus+3 ghost runes), radius=(FocusTier+1)*5,
redstone and 0.35*radius Etherium per tick, 250 max power,
charge rate 50, rune-protected ender teleport interception,
optional DARK 50 power -> 5 magic damage after a blocked teleport.
Historical recipe AMRecipes: WVW/E E/WVW, W=cobblestone_wall,
V=vinteum_dust, E=ender_eye.

CP7 portal/dimension safety remains the owner of custom cross-dimension
traversal. Blocked vanilla EnderTeleportEvent implements the original
Astral Barrier target-location check without an invented portal.
No Forge runtime or compiled JAR is implied.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v240_cp12_astral_barrier_teleport_guard.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def new(path,text):
 p=base/path;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("Astral Barrier duplicate file: "+path)
 p.write_text(text,encoding="utf-8")
def patch(path,old,new_text):
 p=base/path;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("Astral Barrier source anchor drift "+path+" "+repr(old[:90]))
 p.write_text(s.replace(old,new_text,1),encoding="utf-8")

new("common/block/astral/EclipseAstralBarrierBlock.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;

public final class EclipseAstralBarrierBlock extends BaseEntityBlock {
    public EclipseAstralBarrierBlock(){
        super(BlockBehaviour.Properties.copy(Blocks.OBSIDIAN)
            .strength(3f).noOcclusion());
    }
    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state){
        return new EclipseAstralBarrierBlockEntity(pos,state);
    }
    @Nullable @Override public <T extends BlockEntity> BlockEntityTicker<T>
          getTicker(Level level,BlockState state,BlockEntityType<T> type){
        return level.isClientSide()?null:createTickerHelper(type,
            AMBlockEntities.ASTRAL_BARRIER.get(),
            EclipseAstralBarrierBlockEntity::serverTick);
    }
    @Override public InteractionResult use(BlockState state,Level level,BlockPos pos,
              Player player,InteractionHand hand,BlockHitResult hit){
        if(hand!=InteractionHand.MAIN_HAND)return InteractionResult.PASS;
        if(!(level.getBlockEntity(pos) instanceof EclipseAstralBarrierBlockEntity barrier))
            return InteractionResult.PASS;
        if(player.isShiftKeyDown()&&player.getItemInHand(hand).isEmpty()){
            if(!level.isClientSide()){
                barrier.toggleAura();
                player.displayClientMessage(
                    Component.literal("Astral Barrier aura: "+barrier.auraVisible()),true);
            }
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        if(player instanceof ServerPlayer server)
            net.minecraftforge.network.NetworkHooks.openScreen(server,barrier,
                buf->buf.writeBlockPos(pos));
        return InteractionResult.sidedSuccess(level.isClientSide());
    }
    @Override public void onRemove(BlockState current,Level level,BlockPos pos,
                                   BlockState next,boolean moved){
        if(!level.isClientSide()&&!next.is(this) &&
           level.getBlockEntity(pos) instanceof EclipseAstralBarrierBlockEntity be){
            // Only the Focus is REAL inventory. Rune slots are ghost copies,
            // which cannot mint physical rune drops on block destruction.
            var focus=be.slots().extractItem(0,1,false);
            if(!focus.isEmpty())popResource(level,pos,focus);
        }
        super.onRemove(current,level,pos,next,moved);
    }
}
""")

new("common/block/astral/EclipseAstralBarrierBlockEntity.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneAccess;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipsePowerNodePathfinder;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlockEntities;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.items.ItemStackHandler;
import java.util.ArrayList;
import java.util.Comparator;

/** Original 4-slot (Focus + three rune ghosts) Astral Barrier.
 * 5/10/15-block focus radius; redstone and paid Etherium required.
 * All teleport cancellation is server-owned (see EnderTeleport handler).
 */
public final class EclipseAstralBarrierBlockEntity extends BlockEntity implements MenuProvider {
    public static final int POWER_SEARCH_RADIUS=48;
    public static final double ETHERIUM_PER_RADIUS_TICK=.35d;
    public static final int BLOCK_DAMAGE_COST=50;
    public static final float BLOCK_MAGIC_DAMAGE=5f;
    private final ItemStackHandler slots=new ItemStackHandler(4){
        @Override public int getSlotLimit(int slot){return 1;}
        @Override public boolean isItemValid(int slot,ItemStack stack){
            if(stack.isEmpty()||stack.getCount()!=1)return false;
            return slot==0?stack.getItem() instanceof EclipseFocusItem:
                slot>0&&slot<4&&stack.getItem() instanceof ColoredRuneItem;
        }
        @Override protected void onContentsChanged(int slot){
            EclipseAstralBarrierBlockEntity.this.mark();
        }
    };
    private boolean auraVisible;
    private boolean active;
    private double fuelFraction;
    private final ArrayList<BlockPos> powerSources=new ArrayList<>();
    private long lastPowerScan=-1L;
    public EclipseAstralBarrierBlockEntity(BlockPos pos,BlockState state){
        super(AMBlockEntities.ASTRAL_BARRIER.get(),pos,state);
    }
    @Override public Component getDisplayName(){return Component.literal("Astral Barrier");}
    @Override public AbstractContainerMenu createMenu(int id,Inventory inv,Player player){
        return new EclipseAstralBarrierMenu(id,inv,this);
    }
    public ItemStackHandler slots(){return slots;}
    public int radius(){
        int tier=EclipseFocusItem.getFocusLevel(slots.getStackInSlot(0));
        return tier<0?0:Math.min(15,(tier+1)*5);
    }
    public long runeCode(){return EclipseKeystoneAccess.code(slots,1);}
    public boolean auraVisible(){return auraVisible;}
    public void toggleAura(){auraVisible=!auraVisible;mark();}
    public boolean active(){return active&&radius()>0;}
    public double fuelFraction(){return fuelFraction;}
    public void setGhostRune(int slot,ItemStack sample){
        if(slot<1||slot>3)return;
        ItemStack copy=sample.isEmpty()?ItemStack.EMPTY:sample.copy();
        if(!copy.isEmpty()){
            if(!(copy.getItem() instanceof ColoredRuneItem))return;
            copy.setCount(1);
        }
        slots.setStackInSlot(slot,copy);
    }
    private void mark(){
        setChanged();
        if(level instanceof ServerLevel server&&server.hasChunkAt(worldPosition))
            server.sendBlockUpdated(worldPosition,getBlockState(),getBlockState(),3);
    }
    private void scanPower(ServerLevel server){
        powerSources.clear();
        var helper=EtheriumHelper.instance();
        int radius=POWER_SEARCH_RADIUS;
        int inspected=0;
        var choices=new ArrayList<java.util.Map.Entry<BlockPos,Long>>();
        scan:
        for(int cx=(worldPosition.getX()-radius)>>4;
            cx<=(worldPosition.getX()+radius)>>4;cx++)
        for(int cz=(worldPosition.getZ()-radius)>>4;
            cz<=(worldPosition.getZ()+radius)>>4;cz++){
            var probe=new BlockPos(cx<<4,worldPosition.getY(),cz<<4);
            if(!server.hasChunkAt(probe))continue;
            var chunk=server.getChunk(cx,cz,
                net.minecraft.world.level.chunk.ChunkStatus.FULL,false);
            if(chunk==null)continue;
            for(BlockPos point:chunk.getBlockEntitiesPos()){
                if(++inspected>2048)break scan;
                if(point.equals(worldPosition)
                   ||worldPosition.distSqr(point)>(long)radius*radius
                   ||!server.hasChunkAt(point))continue;
                if(helper.getEtheriumProvider(server,point).resolve().isEmpty())continue;
                var path=EclipsePowerNodePathfinder.weightedRoute(
                    server,point,worldPosition);
                if(path==null)continue;
                choices.add(new java.util.AbstractMap.SimpleImmutableEntry<>(
                    point.immutable(),path.squaredDistance()));
            }
        }
        choices.sort(Comparator
            .comparingLong((java.util.Map.Entry<BlockPos,Long> x)->x.getValue())
            .thenComparingLong(x->x.getKey().asLong()));
        for(var entry:choices){
            if(powerSources.size()>=32)break;
            powerSources.add(entry.getKey());
        }
        lastPowerScan=server.getGameTime();
    }
    private boolean debit(ServerLevel server,int units,EtheriumType requiredType){
        if(units<0)return false;
        for(BlockPos point:powerSources){
            if(!server.hasChunkAt(point))continue;
            var maybe=EtheriumHelper.instance().getEtheriumProvider(server,point).resolve();
            if(maybe.isEmpty())continue;
            var provider=maybe.get();
            if(requiredType!=null&&provider.getType()!=requiredType)continue;
            if(provider.getAmount()<Math.max(1,units))continue;
            if(units==0)return true;
            if(provider.consume(server,worldPosition,units)==units)return true;
        }
        return false;
    }
    /** Same original per-tick consumption: 0.35 Etherium * radius.
     * A partial debt is persisted so save/reload cannot mint power.
     */
    public static void serverTick(Level level,BlockPos pos,BlockState state,
                                  EclipseAstralBarrierBlockEntity barrier){
        if(!(level instanceof ServerLevel server))return;
        if(barrier.radius()<=0||!server.hasNeighborSignal(pos)){
            if(barrier.active){barrier.active=false;barrier.mark();}
            return;
        }
        if(barrier.lastPowerScan<0||server.getGameTime()-barrier.lastPowerScan>=20)
            barrier.scanPower(server);
        double due=barrier.fuelFraction+ETHERIUM_PER_RADIUS_TICK*barrier.radius();
        int debit=(int)Math.floor(due);
        boolean paid=barrier.debit(server,debit,null);
        if(paid){
            barrier.fuelFraction=due-debit;
            barrier.setChanged();
        }
        if(barrier.active!=paid){barrier.active=paid;barrier.mark();}
    }
    /** Original DARK 50 power damage is optional; cancellation is not. */
    public void damageBlockedTeleport(LivingEntity blocked){
        if(!(level instanceof ServerLevel server)||!active)return;
        if(debit(server,BLOCK_DAMAGE_COST,EtheriumType.DARK))
            blocked.hurt(server.damageSources().magic(),BLOCK_MAGIC_DAMAGE);
    }
    @Override protected void saveAdditional(CompoundTag tag){
        super.saveAdditional(tag);
        tag.put("cp12AstralSlots",slots.serializeNBT());
        tag.putBoolean("cp12AstralAura",auraVisible);
        tag.putDouble("cp12AstralFuelFraction",fuelFraction);
    }
    @Override public void load(CompoundTag tag){
        super.load(tag);
        active=false;lastPowerScan=-1L;powerSources.clear();
        auraVisible=tag.getBoolean("cp12AstralAura");
        double value=tag.getDouble("cp12AstralFuelFraction");
        fuelFraction=Double.isFinite(value)?Math.max(0,Math.min(.999999,value)):0;
        if(tag.contains("cp12AstralSlots",10))
            slots.deserializeNBT(tag.getCompound("cp12AstralSlots"));
        for(int slot=0;slot<4;slot++){
            ItemStack stack=slots.getStackInSlot(slot);
            if(!stack.isEmpty()&&!slots.isItemValid(slot,stack))
                slots.setStackInSlot(slot,ItemStack.EMPTY);
        }
    }
    @Override public CompoundTag getUpdateTag(){return saveWithoutMetadata();}
    @Override public ClientboundBlockEntityDataPacket getUpdatePacket(){
        return ClientboundBlockEntityDataPacket.create(this);
    }
}
""")

new("common/block/astral/EclipseAstralBarrierMenu.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.items.ItemStackHandler;
import net.minecraftforge.items.SlotItemHandler;

/** Original Astral Barrier GUI: 3 rune ghost slots x62/80/98,y8,
 * one REAL Focus x80,y48, player inventory x8,y98.
 * Ghosts are never transferred into player inventory.
 */
public final class EclipseAstralBarrierMenu extends AbstractContainerMenu {
    private final EclipseAstralBarrierBlockEntity owner;
    public EclipseAstralBarrierMenu(int id,Inventory inv,FriendlyByteBuf data){
        this(id,inv,lookup(inv,data.readBlockPos()));
    }
    private static EclipseAstralBarrierBlockEntity lookup(Inventory inv,BlockPos p){
        return inv.player.level().getBlockEntity(p) instanceof EclipseAstralBarrierBlockEntity be
            ?be:null;
    }
    public EclipseAstralBarrierMenu(int id,Inventory inv,EclipseAstralBarrierBlockEntity be){
        super(AMMenuTypes.ECLIPSE_ASTRAL_BARRIER.get(),id);
        owner=be;
        ItemStackHandler slots=be==null?new ItemStackHandler(4):be.slots();
        for(int n=0;n<3;n++)addSlot(new SlotItemHandler(slots,n+1,62+n*18,8){
            @Override public boolean mayPickup(Player player){return false;}
            @Override public boolean mayPlace(ItemStack item){return false;}
        });
        addSlot(new SlotItemHandler(slots,0,80,48){
            @Override public int getMaxStackSize(){return 1;}
        });
        for(int row=0;row<3;row++)for(int col=0;col<9;col++)
            addSlot(new Slot(inv,9+row*9+col,8+col*18,98+row*18));
        for(int col=0;col<9;col++)
            addSlot(new Slot(inv,col,8+col*18,156));
    }
    @Override public boolean stillValid(Player player){
        if(owner==null||owner.isRemoved()||owner.getLevel()==null)return false;
        BlockPos p=owner.getBlockPos();
        return owner.getLevel().hasChunkAt(p)
            &&owner.getLevel().getBlockEntity(p)==owner
            &&player.distanceToSqr(p.getX()+.5,p.getY()+.5,p.getZ()+.5)<=64;
    }
    @Override public void clicked(int slot,int button,ClickType type,Player player){
        if(slot>=0&&slot<3){
            if(player.level().isClientSide()||!stillValid(player)
                ||type!=ClickType.PICKUP)return;
            if(getCarried().isEmpty()){
                if(button==0)owner.setGhostRune(slot+1,ItemStack.EMPTY);
            }else{
                owner.setGhostRune(slot+1,getCarried());
            }
            broadcastChanges();
            return;
        }
        super.clicked(slot,button,type,player);
    }
    @Override public ItemStack quickMoveStack(Player player,int slot){
        // Focus can be moved by ordinary clicks only; never move rune
        // templates (prevent physical rune duplication).
        return ItemStack.EMPTY;
    }
}
""")

new("common/block/astral/EclipseAstralBarrierTeleportEvents.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneAccess;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.event.entity.living.EnderTeleportEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Blocks original ender teleport landings within a PAID, powered
 * 5/10/15 Astral Barrier unless a matching Keystone rune set is held.
 * No cross-dimensional guesses; CP7 portal code owns dimension travel.
 */
@Mod.EventBusSubscriber(modid="arsmagicalegacy",bus=Mod.EventBusSubscriber.Bus.FORGE)
public final class EclipseAstralBarrierTeleportEvents {
    public static boolean denies(EclipseAstralBarrierBlockEntity barrier,
                                  LivingEntity entity){
        if(!barrier.active())return false;
        if(entity instanceof Player player&&barrier.runeCode()!=0
           &&EclipseKeystoneAccess.authorized(player,barrier.runeCode()))
            return false;
        return true;
    }
    @SubscribeEvent public static void onEnderTeleport(EnderTeleportEvent event){
        LivingEntity entity=event.getEntityLiving();
        if(!(entity.level() instanceof ServerLevel server))return;
        BlockPos target=BlockPos.containing(event.getTargetX(),event.getTargetY(),
                                          event.getTargetZ());
        if(!server.hasChunkAt(target))return;
        // Original max radius is 15, scan only at most 4 nearby loaded
        // chunk-BE indices; never call getChunk() on unloaded chunks.
        for(int cx=(target.getX()-15)>>4;cx<=(target.getX()+15)>>4;cx++)
        for(int cz=(target.getZ()-15)>>4;cz<=(target.getZ()+15)>>4;cz++){
            BlockPos probe=new BlockPos(cx<<4,target.getY(),cz<<4);
            if(!server.hasChunkAt(probe))continue;
            var chunk=server.getChunk(cx,cz,
                net.minecraft.world.level.chunk.ChunkStatus.FULL,false);
            if(chunk==null)continue;
            for(BlockPos at:chunk.getBlockEntitiesPos()){
                if(at.distSqr(target)>225d||!server.hasChunkAt(at))continue;
                if(!(server.getBlockEntity(at) instanceof EclipseAstralBarrierBlockEntity be)
                    ||!be.active()
                    ||at.distSqr(target)>(double)be.radius()*be.radius()
                    ||!denies(be,entity))continue;
                event.setCanceled(true);
                be.damageBlockedTeleport(entity);
                return;
            }
        }
    }
}
""")
# Register exactly one Barrier, BE and Item. Existing CP10 INERT_SPAWNER
# and existing CP8 SEER_STONE remain untouched (no duplicate block).
patch("common/init/AMBlocks.java",
 '    RegistryObject<OcculusBlock>            OCCULUS',
 '''    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierBlock> ASTRAL_BARRIER =
        BLOCKS.register("astral_barrier",
            com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierBlock::new);
    RegistryObject<OcculusBlock>            OCCULUS''')
patch("common/init/AMBlockEntities.java",
 '    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE',
 '''    RegistryObject<BlockEntityType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierBlockEntity>> ASTRAL_BARRIER =
        BLOCK_ENTITY_TYPES.register("astral_barrier", () -> BlockEntityType.Builder.of(
            com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierBlockEntity::new,
            AMBlocks.ASTRAL_BARRIER.get()).build(null));
    RegistryObject<BlockEntityType<AltarCoreBlockEntity>>         ALTAR_CORE''')
patch("common/init/AMItems.java",
 '    RegistryObject<InfinityOrbItem>              INFINITY_ORB',
 '''    RegistryObject<BlockItem> ASTRAL_BARRIER =
        ITEMS.register("astral_barrier", () -> new BlockItem(
            AMBlocks.ASTRAL_BARRIER.get(),ITEM_64));
    RegistryObject<InfinityOrbItem>              INFINITY_ORB''')
patch("common/init/AMMenuTypes.java",
 '    RegistryObject<MenuType<InscriptionTableMenu>> INSCRIPTION_TABLE',
 '''    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierMenu>> ECLIPSE_ASTRAL_BARRIER = AMRegistries.MENU_TYPES.register("astral_barrier", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierMenu::new));
    RegistryObject<MenuType<InscriptionTableMenu>> INSCRIPTION_TABLE''')
patch("common/init/EclipseOriginalCreativeVisibility.java",
 '            event.accept(AMItems.SEER_STONE);',
 '''            event.accept(AMItems.SEER_STONE);
            event.accept(AMItems.ASTRAL_BARRIER);''')

# Use a proper Minecraft default panel for the functional GUI. Original
# Astral GUI art/model and rune particles are CP14 visual work.
new("client/gui/EclipseAstralBarrierScreen.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.astral.EclipseAstralBarrierMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

/** Functional 4-slot menu; exact GUI art is a CP14 fidelity task. */
public final class EclipseAstralBarrierScreen extends AbstractContainerScreen<EclipseAstralBarrierMenu>{
    private static final ResourceLocation BG=
        new ResourceLocation("minecraft","textures/gui/container/generic_54.png");
    public EclipseAstralBarrierScreen(EclipseAstralBarrierMenu menu,
                                    Inventory inv,Component title){
        super(menu,inv,title);imageWidth=176;imageHeight=180;
    }
    @Override protected void renderBg(GuiGraphics graphics,float delta,int x,int y){
        graphics.blit(BG,leftPos,topPos,0,0,imageWidth,imageHeight);
    }
    @Override public void render(GuiGraphics graphics,int x,int y,float delta){
        renderBackground(graphics);
        super.render(graphics,x,y,delta);
        renderTooltip(graphics,x,y);
    }
}
""")
patch("client/ClientInit.java",
 "        MenuScreens.register(AMMenuTypes.ECLIPSE_CRYSTAL_MARKER.get(),",
 """        MenuScreens.register(AMMenuTypes.ECLIPSE_ASTRAL_BARRIER.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseAstralBarrierScreen::new);
        MenuScreens.register(AMMenuTypes.ECLIPSE_CRYSTAL_MARKER.get(),""")

resources=root/"src/main/resources/assets/arsmagicalegacy"
for path,obj in {
 "blockstates/astral_barrier.json":{"variants":{"":{"model":"arsmagicalegacy:block/astral_barrier"}}},
 "models/block/astral_barrier.json":{"parent":"minecraft:block/cube_all",
    "textures":{"all":"minecraft:block/crying_obsidian"}},
 "models/item/astral_barrier.json":{"parent":"arsmagicalegacy:block/astral_barrier"}
}.items():
 p=resources/path;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("Astral Barrier asset collision: "+path)
 p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
recipe=root/"src/main/generated/data/arsmagicalegacy/recipes/astral_barrier.json"
recipe.parent.mkdir(parents=True,exist_ok=True)
if recipe.exists():raise RuntimeError("Astral Barrier recipe collision")
recipe.write_text(json.dumps({
 "type":"minecraft:crafting_shaped","category":"misc",
 "pattern":["WVW","E E","WVW"],
 "key":{"W":{"item":"minecraft:cobblestone_wall"},
        "V":{"item":"arsmagicalegacy:vinteum_dust"},
        "E":{"item":"minecraft:ender_eye"}},
 "result":{"item":"arsmagicalegacy:astral_barrier","count":1}
},indent=2)+"\n",encoding="utf-8")
loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/blocks/astral_barrier.json"
loot.parent.mkdir(parents=True,exist_ok=True)
if loot.exists():raise RuntimeError("Astral Barrier loot collision")
loot.write_text(json.dumps({"type":"minecraft:block","pools":[{"rolls":1,
 "entries":[{"type":"minecraft:item","name":"arsmagicalegacy:astral_barrier"}],
 "conditions":[{"condition":"minecraft:survives_explosion"}]}]},indent=2)+"\n")
for lang,title in (("en_us","Astral Barrier"),("de_de","Astralbarriere")):
 p=resources/"lang"/(lang+".json")
 data=json.loads(p.read_text(encoding="utf-8"))
 data["block.arsmagicalegacy.astral_barrier"]=title
 data["item.arsmagicalegacy.astral_barrier"]=title
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.239")!=1:
 raise RuntimeError("Astral Barrier v2.40 requires v2.39")
props.write_text(s.replace("mod_version=1.5.0-restored.239",
                           "mod_version=1.5.0-restored.240"),encoding="utf-8")
print("CP12 v2.40 Astral Barrier: original 4 slots, Focus radius, runes, 0.35/tick power, EnderTeleport guard, DARK 50 damage, original recipe; source only")
