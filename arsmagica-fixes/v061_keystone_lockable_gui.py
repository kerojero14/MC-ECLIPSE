#!/usr/bin/env python3
"""v0.61: restored dedicated Keystone lockable receptacle GUI.

AM2 GuiKeystoneLockable / ContainerKeystoneLockable used three ghost
rune indicators; this Forge adaptation renders them with synced DataSlots
and performs all lock writes server-side, with distance/key verification.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v061_keystone_lockable_gui.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def add(rel,contents):
 p=base/rel
 if p.exists():raise RuntimeError("v0.61 duplicate "+rel)
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(contents,encoding="utf-8")
def edit(rel,old,new):
 p=base/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError(f"v0.61 anchor {rel} count {s.count(old)}: {old[:110]}")
 p.write_text(s.replace(old,new,1),encoding="utf-8")
add("common/menu/EclipseKeystoneLockMenu.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.menu;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.DataSlot;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/** The lock's three rune positions are visual ghost slots (AM2 semantics),
 * synchronized by the server: no created ItemStacks may be extracted.
 */
public final class EclipseKeystoneLockMenu extends AbstractContainerMenu {
    private final Inventory playerInventory;
    private final BlockPos position;
    private final int[] syncedColors={0,0,0}; // each 0 = blank; 1..16 = rune color + 1
    public EclipseKeystoneLockMenu(int id,Inventory inv,BlockPos pos) {
        super(AMMenuTypes.KEYSTONE_LOCKABLE.get(),id);
        this.playerInventory=inv;
        this.position=pos.immutable();
        for(int i=0;i<3;i++) {
            final int slot=i;
            addDataSlot(new DataSlot() {
                @Override public int get(){
                    if(!inv.player.level().isClientSide()
                        && inv.player.level().getBlockEntity(position)
                            instanceof EclipseKeystoneReceptacleBlockEntity gate) {
                        long code=gate.getLockKey();
                        return (int)((code >>> (slot*16)) & 65535L);
                    }
                    return syncedColors[slot];
                }
                @Override public void set(int value) {
                    syncedColors[slot]=value;
                }
            });
        }
        for(int row=0;row<3;row++)for(int col=0;col<9;col++)
            addSlot(new Slot(inv,9+row*9+col,8+col*18,94+row*18));
        for(int col=0;col<9;col++)
            addSlot(new Slot(inv,col,8+col*18,152));
    }
    public EclipseKeystoneLockMenu(int id,Inventory inv,FriendlyByteBuf buf) {
        this(id,inv,buf.readBlockPos());
    }
    public BlockPos position(){return position;}
    public int runeColor(int slot){return syncedColors[slot]-1;}
    public boolean isLocked(){
        return syncedColors[0]!=0 || syncedColors[1]!=0 || syncedColors[2]!=0;
    }
    @Override public boolean stillValid(Player player) {
        return player==playerInventory.player &&
                player.distanceToSqr(position.getX()+.5d,position.getY()+.5d,
                                     position.getZ()+.5d)<=64d &&
                player.level().getBlockEntity(position)
                    instanceof EclipseKeystoneReceptacleBlockEntity gate &&
                gate.canPlayerAccess(player);
    }
    @Override public ItemStack quickMoveStack(Player player,int slot){
        return ItemStack.EMPTY;
    }
}
""")
add("network/EclipseKeystoneLockPacket.java", """package com.github.minecraftschurlimods.arsmagicalegacy.network;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneReceptacleBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneLockMenu;
import com.github.minecraftschurlimods.simplenetlib.IPacket;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.network.NetworkEvent;

/** Authenticated lock editor. Never trusts an arbitrary client-supplied
 * key or block position. The open menu binds a position and access policy.
 */
public record EclipseKeystoneLockPacket(BlockPos pos,boolean clear) implements IPacket {
    public static final ResourceLocation ID=new ResourceLocation(ArsMagicaAPI.MOD_ID,"keystone_lockable");
    public EclipseKeystoneLockPacket(FriendlyByteBuf buf){
        this(buf.readBlockPos(),buf.readBoolean());
    }
    @Override public ResourceLocation id(){return ID;}
    @Override public void serialize(FriendlyByteBuf buf){
        buf.writeBlockPos(pos);buf.writeBoolean(clear);
    }
    @Override public void handle(NetworkEvent.Context context) {
        context.enqueueWork(()->{
            ServerPlayer player=context.getSender();
            if(player==null || !(player.containerMenu instanceof EclipseKeystoneLockMenu menu)
                    || !menu.position().equals(pos) || !menu.stillValid(player))return;
            if(!(player.level().getBlockEntity(pos)
                    instanceof EclipseKeystoneReceptacleBlockEntity gate) ||
                    gate.isActive() || !gate.canPlayerAccess(player))return;
            long key=0L;
            if(!clear) {
                // Matching key must physically exist in the player's inventory.
                // Never accept a client-sent color combination.
                for(int i=0;i<player.getInventory().getContainerSize();i++) {
                    var candidate=player.getInventory().getItem(i);
                    if(candidate.getItem() instanceof EclipseKeystoneItem) {
                        long found=EclipseKeystoneItem.getKey(candidate);
                        if(found!=0L) {key=found;break;}
                    }
                }
                if(key==0L){
                    player.displayClientMessage(Component.literal(
                        "You need a Keystone programmed with three runes"),true);
                    return;
                }
            }
            if(!gate.configureLock(key)) {
                player.displayClientMessage(Component.literal("Keystone lock is busy"),true);
            }else{
                player.displayClientMessage(Component.literal(clear?
                    "Keystone lock cleared":"Keystone rune lock updated"),true);
            }
            menu.broadcastChanges();
        });
    }
}
""")
add("client/gui/EclipseKeystoneLockScreen.java", """package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.ArsMagicaLegacy;
import com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneLockMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneLockPacket;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.DyeColor;

/** Original three rune lock GUI, showing synchronized rune colors and
 * server-authoritative "use inventory key" / "clear" actions.
 */
public final class EclipseKeystoneLockScreen extends AbstractContainerScreen<EclipseKeystoneLockMenu> {
    public EclipseKeystoneLockScreen(EclipseKeystoneLockMenu menu,Inventory inventory,Component title){
        super(menu,inventory,title);
        imageWidth=176;imageHeight=178;
        titleLabelX=9;titleLabelY=7;
        inventoryLabelY=82;
    }
    @Override protected void init(){
        super.init();
        addRenderableWidget(Button.builder(Component.literal("Apply Keystone"),
                b->send(false)).bounds(leftPos+8,topPos+52,76,18).build());
        addRenderableWidget(Button.builder(Component.literal("Clear Lock"),
                b->send(true)).bounds(leftPos+92,topPos+52,76,18).build());
    }
    private void send(boolean clear){
        ArsMagicaLegacy.NETWORK_HANDLER.sendToServer(
                new EclipseKeystoneLockPacket(menu.position(),clear));
    }
    @Override protected void renderBg(GuiGraphics g,float partial,int mouseX,int mouseY){
        g.fill(leftPos,topPos,leftPos+imageWidth,topPos+imageHeight,0xff201b2c);
        g.fill(leftPos+4,topPos+3,leftPos+172,topPos+75,0xff31283e);
        for(int i=0;i<3;i++){
            int x=leftPos+52+i*24,y=topPos+29;
            g.fill(x-2,y-2,x+18,y+18,0xff594b68);
            int rune=menu.runeColor(i);
            if(rune>=0 && rune<16) {
                int rgb=0xff000000|DyeColor.byId(rune).getTextColor();
                g.fill(x,y,x+16,y+16,rgb);
            } else g.fill(x,y,x+16,y+16,0xff181622);
        }
    }
    @Override protected void renderLabels(GuiGraphics g,int mouseX,int mouseY){
        g.drawString(font,"Keystone Receptacle",9,7,0xffe7d5ff,false);
        g.drawString(font,menu.isLocked()?"Rune lock: active":"Rune lock: open",9,74,0xffd7c7e3,false);
        g.drawString(font,"Inventory",9,84,0xffd7c7e3,false);
    }
    @Override public void render(GuiGraphics g,int mouseX,int mouseY,float partial){
        renderBackground(g);
        super.render(g,mouseX,mouseY,partial);
        renderTooltip(g,mouseX,mouseY);
    }
}
""")
edit("common/init/AMMenuTypes.java",
'    RegistryObject<MenuType<SpellBookMenu>>        SPELL_BOOK',
'    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneLockMenu>> KEYSTONE_LOCKABLE = AMRegistries.MENU_TYPES.register("keystone_lockable", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneLockMenu::new));\n    RegistryObject<MenuType<SpellBookMenu>>        SPELL_BOOK')
edit("ArsMagicaLegacy.java",
'        NETWORK_HANDLER.register(com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneEditPacket.ID, com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneEditPacket.class, NetworkDirection.PLAY_TO_SERVER);',
'        NETWORK_HANDLER.register(com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneEditPacket.ID, com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneEditPacket.class, NetworkDirection.PLAY_TO_SERVER);\n'
'        NETWORK_HANDLER.register(com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneLockPacket.ID, com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneLockPacket.class, NetworkDirection.PLAY_TO_SERVER);')
edit("client/ClientInit.java",
'        MenuScreens.register(AMMenuTypes.KEYSTONE_EDITOR.get(),\n                com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneScreen::new);',
'        MenuScreens.register(AMMenuTypes.KEYSTONE_EDITOR.get(),\n                com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneScreen::new);\n'
'        MenuScreens.register(AMMenuTypes.KEYSTONE_LOCKABLE.get(),\n                com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneLockScreen::new);')

rel="common/block/keystone/EclipseKeystoneReceptacleBlock.java"
p=base/rel;s=p.read_text(encoding="utf-8")
before="""        if(player.isShiftKeyDown()) {
            // Original lockable UI is not yet ported: sneak-use the key to
            // configure, sneak-use empty hand (with the key in inventory) to
            // clear. Never overwrite an active portal's configuration.
            if(gate.isActive()) {
                player.displayClientMessage(Component.literal(
                        "Close the gateway before changing its rune lock"),true);
                return InteractionResult.FAIL;
            }
            if(stack.getItem() instanceof EclipseKeystoneItem) {
                long newKey=EclipseKeystoneItem.getKey(stack);
                if(newKey==0L || !gate.configureLock(newKey)) {
                    player.displayClientMessage(Component.literal(
                            "Program three runes on the Keystone first"),true);
                    return InteractionResult.FAIL;
                }
                player.displayClientMessage(Component.literal("Rune lock configured"),true);
                return InteractionResult.CONSUME;
            }
            if(stack.isEmpty() && gate.configureLock(0L)) {
                player.displayClientMessage(Component.literal("Rune lock cleared"),true);
                return InteractionResult.CONSUME;
            }
            return InteractionResult.FAIL;
        }"""
after="""        if(player.isShiftKeyDown()) {
            // AM2 opens a distinct lockable menu when sneaking. Only players
            // carrying an authorized Keystone pass the v0.59 access guard.
            if(player instanceof net.minecraft.server.level.ServerPlayer server) {
                net.minecraftforge.network.NetworkHooks.openScreen(server,
                    new net.minecraft.world.SimpleMenuProvider(
                        (id,inventory,viewer) -> new com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneLockMenu(id,inventory,pos),
                        Component.literal("Keystone Receptacle")),
                    buffer -> buffer.writeBlockPos(pos));
            }
            return InteractionResult.CONSUME;
        }"""
if s.count(before)!=1:raise RuntimeError("Keystone block lockable replacement hook failed")
p.write_text(s.replace(before,after,1),encoding="utf-8")
print("PASS v0.61 dedicated Keystone lockable screen, 3 synced rune slots and server-only lock packet")
