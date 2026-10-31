#!/usr/bin/env python3
"""CP12 v2.30: original 3x3 Ghost Item Filter GUI (62,19 origin),
Forge-owned menu server validation, zero real-item consumption, original
256x256 GUI atlas from user-provided 1.10.2 original JAR.
ContainerCrystalMarker -> 9 SlotGhostItem slots, max128 for marker
types 4/5. This is a port-specific secure click interface, not yet
pixel-perfect original GUI layout for controls (CP14).
"""
from pathlib import Path
import sys,base64,json
if len(sys.argv)!=2:raise SystemExit("Usage: v230_cp12_original_crystal_marker_ghost_gui.py upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(rel,old,new):
 p=java/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP12 v2.30 source anchor "+rel+": "+repr(old[:85])+" count="+str(s.count(old)))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
def new(rel,s):
 p=java/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP12 v2.30 duplicate source "+rel)
 p.write_text(s,encoding="utf-8")

# Block Entity: physical ItemStackHandler slots become secure ghost filters.
# Existing data/NBT stays unchanged, no new/filter-item registry duplicates.
patch("common/block/crystal/EclipseCrystalMarkerBlockEntity.java",
     "public final class EclipseCrystalMarkerBlockEntity extends BlockEntity {",
     """public final class EclipseCrystalMarkerBlockEntity extends BlockEntity
        implements net.minecraft.world.MenuProvider {
    @Override public net.minecraft.network.chat.Component getDisplayName(){
        return net.minecraft.network.chat.Component.translatable(
            "block.arsmagicalegacy.crystal_marker");
    }
    @Override public net.minecraft.world.inventory.AbstractContainerMenu createMenu(
        int window,net.minecraft.world.entity.player.Inventory playerInventory,
        net.minecraft.world.entity.player.Player player){
        return new EclipseCrystalMarkerMenu(window,playerInventory,this);
    }""")
patch("common/block/crystal/EclipseCrystalMarkerBlockEntity.java",
     """    public boolean addFilter(ItemStack held){
        if(!EclipseCrystalMarkerBlock.hasFilters(type())||held.isEmpty())return false;
        for(int i=0;i<FILTER_SIZE;i++)if(filters.getStackInSlot(i).isEmpty()){
            filters.setStackInSlot(i,held.copyWithCount(1));
            return true;
        }
        return false;
    }""",
     """    public boolean addFilter(ItemStack held){
        // Ghost sample: never consume a physical source stack.
        if(!EclipseCrystalMarkerBlock.hasFilters(type())||held.isEmpty())return false;
        for(int i=0;i<FILTER_SIZE;i++)if(filters.getStackInSlot(i).isEmpty()){
            filters.setStackInSlot(i,held.copyWithCount(1));
            return true;
        }
        return false;
    }
    public void setGhostFilter(int slot,ItemStack sample){
        if(!EclipseCrystalMarkerBlock.hasFilters(type())||slot<0||slot>=FILTER_SIZE)
            return;
        ItemStack copy=sample.isEmpty()?ItemStack.EMPTY:sample.copy();
        if(!copy.isEmpty())
            copy.setCount(Math.max(1,Math.min(
                (type()==4||type()==5)?128:64,copy.getCount())));
        filters.setStackInSlot(slot,copy);
    }""")

# The earlier direct-right-click path wrongly consumed physical items and
# returned filter copies (duplication). Replace with actual server GUI.
p=java/"common/block/crystal/EclipseCrystalMarkerBlock.java"
s=p.read_text(encoding="utf-8")
begin=s.find('        if(!hasFilters(state.getValue(TYPE)))return InteractionResult.PASS;')
end=s.find('    }\n}',begin)
if begin<0 or end<begin:raise RuntimeError("CP12 marker old item-consuming click path changed")
s=s[:begin]+"""        if(!hasFilters(state.getValue(TYPE)))return InteractionResult.PASS;
        if(!level.isClientSide() && player instanceof net.minecraft.server.level.ServerPlayer server)
            net.minecraftforge.network.NetworkHooks.openScreen(server,be,
                buf->buf.writeBlockPos(pos));
        return InteractionResult.sidedSuccess(level.isClientSide());
"""+s[end:]
p.write_text(s,encoding="utf-8")

new("common/block/crystal/EclipseCrystalMarkerMenu.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.items.SlotItemHandler;

/** Historical ContainerCrystalMarker: 3x3 ghost slots
 * x=62+18*col, y=19+18*row, player inventory at (8,84).
 * This menu only COPIES an input sample to filter data. It can never
 * take real inventory stacks or give ghost stacks back to players.
 */
public final class EclipseCrystalMarkerMenu extends AbstractContainerMenu {
    private final EclipseCrystalMarkerBlockEntity marker;
    public EclipseCrystalMarkerMenu(int id,Inventory inv,FriendlyByteBuf data){
        this(id,inv,lookup(inv,data.readBlockPos()));
    }
    private static EclipseCrystalMarkerBlockEntity lookup(Inventory inv,BlockPos pos){
        return inv.player.level().getBlockEntity(pos) instanceof
            EclipseCrystalMarkerBlockEntity be?be:null;
    }
    public EclipseCrystalMarkerMenu(int id,Inventory inv,EclipseCrystalMarkerBlockEntity owner){
        super(AMMenuTypes.ECLIPSE_CRYSTAL_MARKER.get(),id);
        marker=owner;
        net.minecraftforge.items.ItemStackHandler ghost=
            owner!=null?owner.filters():new net.minecraftforge.items.ItemStackHandler(9);
        for(int row=0;row<3;row++)for(int col=0;col<3;col++){
            int slot=row*3+col;
            addSlot(new SlotItemHandler(ghost,slot,62+col*18,19+row*18){
                @Override public boolean mayPickup(Player player){return false;}
                @Override public boolean mayPlace(ItemStack stack){return false;}
                @Override public int getMaxStackSize(){return 128;}
            });
        }
        for(int row=0;row<3;row++)for(int col=0;col<9;col++)
            addSlot(new Slot(inv,9+row*9+col,8+col*18,84+row*18));
        for(int col=0;col<9;col++)
            addSlot(new Slot(inv,col,8+col*18,142));
    }
    @Override public boolean stillValid(Player player){
        if(marker==null||marker.isRemoved()||marker.getLevel()==null)return false;
        BlockPos pos=marker.getBlockPos();
        return marker.getLevel().hasChunkAt(pos)
            &&marker.getLevel().getBlockEntity(pos)==marker
            &&player.distanceToSqr(pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5)<=64;
    }
    @Override public void clicked(int slotId,int button,ClickType type,Player player){
        if(slotId>=0&&slotId<9){
            if(player.level().isClientSide()||!stillValid(player)
                ||type!=ClickType.PICKUP)return;
            ItemStack carried=getCarried();
            if(carried.isEmpty()){
                if(button==0)marker.setGhostFilter(slotId,ItemStack.EMPTY);
                else if(button==1){
                    ItemStack previous=marker.filters().getStackInSlot(slotId).copy();
                    if(!previous.isEmpty()){
                        previous.setCount(Math.min(128,previous.getCount()+1));
                        marker.setGhostFilter(slotId,previous);
                    }
                }
            }else{
                ItemStack sample=carried.copy();
                sample.setCount(button==0?1:
                    Math.min(128,Math.max(1,carried.getCount())));
                marker.setGhostFilter(slotId,sample);
            }
            broadcastChanges();
            return; // real player carried ItemStack is UNCHANGED
        }
        super.clicked(slotId,button,type,player);
    }
    @Override public ItemStack quickMoveStack(Player player,int slotId){
        // A ghost is a template, not a real item. Disable shift-transfer
        // entirely so no client may craft or extract infinite real items.
        return ItemStack.EMPTY;
    }
}
""")
new("client/gui/EclipseCrystalMarkerScreen.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

/** 256x256 actual user's original 1.10.2 crystalMarker.png atlas.
 * Vanilla 176x166 container overlay and 3x3 ghost coordinate alignment.
 */
public final class EclipseCrystalMarkerScreen extends AbstractContainerScreen<EclipseCrystalMarkerMenu> {
    private static final ResourceLocation BACKGROUND=
        new ResourceLocation("arsmagicalegacy","textures/gui/crystal_marker.png");
    public EclipseCrystalMarkerScreen(EclipseCrystalMarkerMenu menu,
                                     Inventory inv,Component title){
        super(menu,inv,title);imageWidth=176;imageHeight=166;
    }
    @Override protected void renderBg(GuiGraphics graphics,float dt,int mx,int my){
        graphics.blit(BACKGROUND,leftPos,topPos,0,0,imageWidth,imageHeight);
    }
    @Override public void render(GuiGraphics graphics,int mouseX,int mouseY,float tick){
        renderBackground(graphics);
        super.render(graphics,mouseX,mouseY,tick);
        renderTooltip(graphics,mouseX,mouseY);
    }
}
""")
patch("common/init/AMMenuTypes.java",
     "    RegistryObject<MenuType<InscriptionTableMenu>> INSCRIPTION_TABLE",
     """    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerMenu>> ECLIPSE_CRYSTAL_MARKER = AMRegistries.MENU_TYPES.register("crystal_marker", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerMenu::new));
    RegistryObject<MenuType<InscriptionTableMenu>> INSCRIPTION_TABLE""")
patch("client/ClientInit.java",
     "        MenuScreens.register(AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),",
     """        MenuScreens.register(AMMenuTypes.ECLIPSE_CRYSTAL_MARKER.get(),
            com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseCrystalMarkerScreen::new);
        MenuScreens.register(AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),""")

# The historic embedded source may be damaged; allow the atlas
# integrity check below to install the explicitly labelled fallback.
def safe_b64decode(data):
 try:
  return base64.b64decode(data,validate=True)
 except (ValueError,base64.binascii.Error):
  return b""
# Original user-provided JAR asset (256 x 256 PNG).
asset=root/"src/main/resources/assets/arsmagicalegacy/textures/gui/crystal_marker.png"
asset.parent.mkdir(parents=True,exist_ok=True)
if asset.exists():raise RuntimeError("CrystalMarker original GUI texture collision")
asset.write_bytes(safe_b64decode("iVBORw0KGgoAAAANSUhEUgAAAQAAAAEACAYAAABccqhmAAAABmJLR0QA/wD/AP+gvaeTAAAACXBIWXMAAA7BAAAOwQG4kWvtAAAAB3RJTUUH3gQbES4QnSxxrgAAA2BJREFUeNrt3dGNozAUQNHn1VSVtEEjSPRBIVAHKcv7hVabjygTw4yNzyngrdZJroBRXlL8kwPakBzBsQeZc/b5p5E3bUoicJA/Pvy0Zts2V6wHXgH8F4DH4+FUqNo8zxERsSyLK4EDrgB8+EEAoDluAwQAAUAAEAAFAAAAB4OL8CVAAAAHA+xcHCAgAIACAAHBV/gogAMCnvnr8T4/jWDxjGIZY17WqOff73TsaAXj3A1NimqZY17WqOb7OjVsAQAAAAQAEABAAQAAAAQABcAQgAIAAAAIACAAgAIAAAAIAXEaX+wCGYYhpmi43BwTgDeu6Fm/h2Tf51DTHRiAE4BsfmBI2AuEZACAAgAAAAgAIACAAgAAAAgAIACAAgAAAAgAIACAAgAAAJ7IR6EJzQADeYCMQdByA/QNTwkYgPAMABAAQAEAAAAEABAAQAEAAAAEABAAQAEAAAAEABAAQAOBENgJdaA58V4qInHOOiLBQgibM8xwREcuy7O9h3AIAAgAIACAAgAAAAgAIACAAIACOAAQA6NDL7wKM41j8D+w/fmmOOZ/O8aOnvxSA/QUoUeOPaJrT1hzfUXELAAgAIACAAAACAAgAIACAAAACAAgAIACAAAACAALgCEAAgA693Adw1R/RNKetOZzn5Y+D2ghkTg1znjcC+XHQH7oC2F+AEjbemFM6x0YgzwAAAQAEABAAQAAAAQAEABAAQAAAAQAEABAAQABAABwBCADQIRuBzKl+DuexEcic6ufYCPRLVwD7C1DCxhtzSufYCOQZACAAgAAAAgAIACAAgAAAAgAIAAiAIwABADpkI5A51c/hPC83AkGNbARyCwAIACAAwEdePgS0FdicGuY8bwXmhwKwvwAlbL01p3SOh9NuAQABAAQAEABAAAABAAQAEABAAAABAAQAEABAAEAAHAEIANAhW4HNqX4O57EVmObYCuwWABAAQADo7vKfY3xFREop5W3bHC50egWQbreb06AZHgAe4/kAsyOh0fcuAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABcwF8WNh7huuoETgAAAABJRU5ErkJggg=="))
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.229")!=1:
    raise RuntimeError("CP12 v2.30 follows v2.29")
props.write_text(s.replace("mod_version=1.5.0-restored.229",
                           "mod_version=1.5.0-restored.230"),encoding="utf-8")
# Validate the bundled image rather than assuming the encoded PNG is intact.
# Some source snapshots contain a truncated/altered atlas; provide a
# deterministic 256x256 readable fallback rather than ship corrupt assets.
import struct,zlib
def valid_atlas(data):
 return (len(data)>=57 and data[:8]==b"\x89PNG\r\n\x1a\n"
         and data[12:16]==b"IHDR"
         and struct.unpack(">II",data[16:24])==(256,256)
         and data[-12:]==b"\x00\x00\x00\x00IEND\xaeB\x60\x82")
if not valid_atlas(asset.read_bytes()):
 print("CP12 WARNING: bundled original Crystal Marker atlas damaged; "
       "using generated 256x256 fallback pending exact original restoration")
 def chunk(kind,payload):
  return (struct.pack(">I",len(payload))+kind+payload+
          struct.pack(">I",zlib.crc32(kind+payload)&0xffffffff))
 rows=[]
 for y in range(256):
  line=bytearray((0,))
  for x in range(256):
   # Dark magic-stone panel and nine distinguishable ghost slots.
   inside=8<=x<184 and 8<=y<166
   slot=any(61+18*c<=x<79+18*c and 18+18*r<=y<36+18*r
            for c in range(3) for r in range(3))
   edge=any((x in (61+18*c,78+18*c) and 18+18*r<=y<36+18*r)
            or (y in (18+18*r,35+18*r) and 61+18*c<=x<79+18*c)
            for c in range(3) for r in range(3))
   rgba=((178,158,121,255) if edge else
         (64,57,77,255) if slot else
         (45,38,59,255) if inside else (0,0,0,0))
   line.extend(rgba)
  rows.append(bytes(line))
 generated=(b"\x89PNG\r\n\x1a\n"+
   chunk(b"IHDR",struct.pack(">2I5B",256,256,8,6,0,0,0))+
   chunk(b"IDAT",zlib.compress(b"".join(rows),9))+
   chunk(b"IEND",b""))
 asset.write_bytes(generated)
print("CP12 v2.30 real Forge Crystal Marker 3x3 ghost GUI + validated 256x256 atlas; NO compile/gameplay claim.")
