#!/usr/bin/env python3
"""CP7 v1.40 – original Spell-Sealed Door UI, real spell slot, and break guard.

Historical ContainerSpellSealedDoor: three ghost Rune slots 0..2 at
x62/80/98,y8, ONE real spell ItemStack slot 3 at 80,48, player inventory
98..134, hotbar y156, GuiSpellSealedDoor uses astralBarrierGui.png.
All editor and actual SpellItem slot operations run on server.
"""
from pathlib import Path
import json,sys,base64
if len(sys.argv)!=2:raise SystemExit("Usage: v140_cp7_spell_sealed_menu_security.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def add(rel,body):
    f=src/rel
    if f.exists():raise RuntimeError("v140 already exists "+rel)
    f.parent.mkdir(parents=True,exist_ok=True);f.write_text(body,encoding="utf-8")
def patch(rel,old,new):
    f=src/rel;s=f.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("CP7 v140 drift "+rel+": "+repr(old[:110]))
    f.write_text(s.replace(old,new,1),encoding="utf-8")

add("common/block/keystone/EclipseSpellSealedDoorMenu.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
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

/** Three non-consuming original rune ghosts + one REAL SpellItem slot.
 * Remote/client NEVER chooses a spell key; it is recomputed from the
 * validated spell stack whenever contents[3] changes.
 */
public final class EclipseSpellSealedDoorMenu extends AbstractContainerMenu {
    private final EclipseSpellSealedDoorBlockEntity door;
    private static EclipseSpellSealedDoorBlockEntity at(Inventory inv,BlockPos pos){
        return inv.player.level().getBlockEntity(pos) instanceof
            EclipseSpellSealedDoorBlockEntity be?be:null;
    }
    public EclipseSpellSealedDoorMenu(int id,Inventory player,FriendlyByteBuf buf){
        this(id,player,at(player,buf.readBlockPos()));
    }
    public EclipseSpellSealedDoorMenu(int id,Inventory player,EclipseSpellSealedDoorBlockEntity be){
        super(AMMenuTypes.SPELL_SEALED_DOOR.get(),id);
        door=be;
        ItemStackHandler slot=be!=null?be.inventory():new ItemStackHandler(4);
        for(int i=0;i<3;i++)addSlot(new SlotItemHandler(slot,i,62+i*18,8){
            @Override public boolean mayPlace(ItemStack incoming){return false;}
            @Override public boolean mayPickup(Player player){return false;}
            @Override public int getMaxStackSize(){return 1;}
        });
        addSlot(new SlotItemHandler(slot,3,80,48){
            @Override public boolean mayPlace(ItemStack stack){
                return stack.is(AMItems.SPELL.get());
            }
            @Override public int getMaxStackSize(){return 1;}
        });
        for(int row=0;row<3;row++)for(int col=0;col<9;col++)
            addSlot(new Slot(player,9+row*9+col,8+col*18,98+row*18));
        for(int i=0;i<9;i++)addSlot(new Slot(player,i,8+i*18,156));
    }
    @Override public boolean stillValid(Player player){
        if(door==null || door.isRemoved() || door.getLevel()==null ||
           !door.canAccess(player))return false;
        BlockPos pos=door.getBlockPos();
        return door.getLevel().hasChunkAt(pos) &&
            door.getLevel().getBlockEntity(pos)==door &&
            player.distanceToSqr(pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5)<=64;
    }
    @Override public void clicked(int slot,int button,ClickType type,Player player){
        if(slot>=0 && slot<3){
            if(!stillValid(player) || player.level().isClientSide ||
               type!=ClickType.PICKUP || button!=0)return;
            ItemStack cursor=getCarried();
            if(cursor.isEmpty())door.inventory().setStackInSlot(slot,ItemStack.EMPTY);
            else if(cursor.getItem() instanceof ColoredRuneItem){
                ItemStack copy=cursor.copy();copy.setCount(1);
                door.inventory().setStackInSlot(slot,copy);
            }
            broadcastChanges();
            return;
        }
        if(!stillValid(player))return;
        super.clicked(slot,button,type,player);
    }
    @Override public ItemStack quickMoveStack(Player player,int index){
        if(!stillValid(player) || index<3 || index>=40)return ItemStack.EMPTY;
        Slot slot=slots.get(index);
        if(!slot.hasItem() || !slot.mayPickup(player))return ItemStack.EMPTY;
        ItemStack remaining=slot.getItem(),copy=remaining.copy();
        if(index==3){
            if(!moveItemStackTo(remaining,4,40,true))return ItemStack.EMPTY;
        }else if(remaining.is(AMItems.SPELL.get()) &&
                 !slots.get(3).hasItem()){
            if(!moveItemStackTo(remaining,3,4,false))return ItemStack.EMPTY;
        }else if(index>=4 && index<31){
            if(!moveItemStackTo(remaining,31,40,false))return ItemStack.EMPTY;
        }else if(index>=31){
            if(!moveItemStackTo(remaining,4,31,false))return ItemStack.EMPTY;
        }else return ItemStack.EMPTY;
        if(remaining.isEmpty())slot.set(ItemStack.EMPTY);else slot.setChanged();
        if(remaining.getCount()==copy.getCount())return ItemStack.EMPTY;
        slot.onTake(player,remaining);
        return copy;
    }
    @Override public void removed(Player player){
        super.removed(player);
        if(door!=null && !player.level().isClientSide)
            door.rebuildSpellKey();
    }
}
""")

add("client/gui/EclipseSpellSealedDoorScreen.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

/** Original AM2 spell-sealed door background (astralBarrierGui.png)
 * with 3 rune-ghosts and 1 actual spell slot.
 */
public final class EclipseSpellSealedDoorScreen
        extends AbstractContainerScreen<EclipseSpellSealedDoorMenu> {
    private static final ResourceLocation BG=new ResourceLocation(
       "arsmagicalegacy","textures/gui/spell_sealed_door.png");
    public EclipseSpellSealedDoorScreen(EclipseSpellSealedDoorMenu menu,
            Inventory inventory,Component title){
        super(menu,inventory,title);
        imageWidth=176;imageHeight=180;
        inventoryLabelY=84;
    }
    @Override protected void renderBg(GuiGraphics graphics,float tick,int x,int y){
        graphics.blit(BG,leftPos,topPos,0,0,imageWidth,imageHeight);
    }
    @Override public void render(GuiGraphics graphics,int x,int y,float time){
        renderBackground(graphics);
        super.render(graphics,x,y,time);
        renderTooltip(graphics,x,y);
    }
}
""")

patch("common/init/AMMenuTypes.java",
'    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockMenu>> KEYSTONE_LOCK = AMRegistries.MENU_TYPES.register("keystone_lock", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockMenu::new));',
'    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorMenu>> SPELL_SEALED_DOOR = AMRegistries.MENU_TYPES.register("spell_sealed_door", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorMenu::new));\n    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockMenu>> KEYSTONE_LOCK = AMRegistries.MENU_TYPES.register("keystone_lock", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockMenu::new));')
patch("client/ClientInit.java",
'        MenuScreens.register(AMMenuTypes.KEYSTONE_LOCK.get(),\n            com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneLockScreen::new);',
'        MenuScreens.register(AMMenuTypes.KEYSTONE_LOCK.get(),\n            com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneLockScreen::new);\n        MenuScreens.register(AMMenuTypes.SPELL_SEALED_DOOR.get(),\n            com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseSpellSealedDoorScreen::new);')

# Original 1.10.2 Spell-Sealed Door does not permit protected BREAK.
patch("common/block/keystone/EclipseKeystoneBreakProtection.java",
'        if(event.getState().is(AMBlocks.KEYSTONE_DOOR.get()) ||',
'''        if(event.getState().is(AMBlocks.SPELL_SEALED_DOOR.get())){
            var player=event.getPlayer();
            if(player==null || player.level().isClientSide())return;
            net.minecraft.core.BlockPos actual=event.getPos();
            if(event.getState().getValue(net.minecraft.world.level.block.DoorBlock.HALF)
                ==net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER)
                actual=actual.below();
            if(player.level().hasChunkAt(actual)
              && player.level().getBlockEntity(actual) instanceof
                    EclipseSpellSealedDoorBlockEntity sealed
              && !sealed.canAccess(player)){
                event.setCanceled(true);
                player.displayClientMessage(Component.translatable(
                    "message.arsmagicalegacy.keystone_lock_denied"),true);
            }
            return;
        }
        if(event.getState().is(AMBlocks.KEYSTONE_DOOR.get()) ||''')

asset=Path(__file__).resolve().parent/"assets/original_cp7_spell_sealed_gui.b64"
png=base64.b64decode(asset.read_text(encoding="ascii"))
if not png.startswith(b"\x89PNG\r\n\x1a\n"):raise RuntimeError("Invalid original GUI PNG")
target=root/"src/main/resources/assets/arsmagicalegacy/textures/gui/spell_sealed_door.png"
target.parent.mkdir(parents=True,exist_ok=True)
if target.exists():raise RuntimeError("Duplicate spell door GUI sprite")
target.write_bytes(png)
lang=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
data=json.loads(lang.read_text(encoding="utf-8"))
data["block.arsmagicalegacy.spell_sealed_door"]="Spell-Sealed Door"
lang.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
v=root/"gradle.properties"
p=v.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.139")!=1:raise RuntimeError("CP7 v1.40 follows v1.39")
v.write_text(p.replace("mod_version=1.5.0-restored.139",
                       "mod_version=1.5.0-restored.140"),encoding="utf-8")
print("CP7 v1.40: original Spell-Sealed Door GUI, 3 ghost and real SpellItem slot, server re-evaluates components, unauthorized break denied")
