#!/usr/bin/env python3
"""CP7 v1.34 – original Keystone Chest Menu/GUI and server-side break rules.

Historical ContainerKeystoneChest: 27 storage slots at x8..152,y30..66,
three GHOST rune slots (27-29) at x62,80,98 y8, player rows at y98,
hotbar y156. Original SlotGhostRune has maxStackSize=1,
mayPickup=false, and does NOT consume inserted runes.
The chest must validate a matching Keystone anywhere in player inventory.
"""
from pathlib import Path
import base64,hashlib,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v134_cp7_chest_menu_and_permissions.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def create(rel,source):
    p=base/rel
    if p.exists():raise RuntimeError("CP7 v134 duplicate class "+rel)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(source,encoding="utf-8")
def patch(rel,old,new):
    p=base/rel;s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("CP7 v134 drift "+rel+" count="+str(s.count(old))+" "+old[:90])
    p.write_text(s.replace(old,new,1),encoding="utf-8")

create("common/block/keystone/EclipseKeystoneChestMenu.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.items.SlotItemHandler;

/** The 27 real slots and THREE GHOST rune slots in original AM2:
 * 27..29 hold only copied rune appearances, not consumed physical runes.
 * No client-supplied key or player identity is ever authoritative.
 */
public final class EclipseKeystoneChestMenu extends AbstractContainerMenu {
    private static final int STORAGE=27,RUNE_FIRST=27,PLAYER_FIRST=30,
                             PLAYER_END=66;
    private final EclipseKeystoneChestBlockEntity chest;

    private static EclipseKeystoneChestBlockEntity lookup(Inventory inv,BlockPos pos){
        return inv.player.level().getBlockEntity(pos) instanceof
                EclipseKeystoneChestBlockEntity chest ? chest : null;
    }
    public EclipseKeystoneChestMenu(int id,Inventory inv,FriendlyByteBuf buf){
        this(id,inv,lookup(inv,buf.readBlockPos()));
    }
    public EclipseKeystoneChestMenu(int id,Inventory inv,
                                   EclipseKeystoneChestBlockEntity owner){
        super(AMMenuTypes.KEYSTONE_CHEST.get(),id);
        chest=owner;
        var handler=owner!=null ? owner.getInventory()
              : new net.minecraftforge.items.ItemStackHandler(30);
        for(int row=0;row<3;row++)for(int col=0;col<9;col++)
            addSlot(new SlotItemHandler(handler,row*9+col,8+col*18,30+row*18){
                @Override public boolean mayPickup(Player player){
                    return chest!=null && chest.canAccess(player);
                }
            });
        for(int i=0;i<3;i++) {
            final int index=i;
            addSlot(new SlotItemHandler(handler,27+i,62+i*18,8){
                @Override public boolean mayPlace(ItemStack value){return false;}
                @Override public boolean mayPickup(Player player){return false;}
                @Override public int getMaxStackSize(){return 1;}
            });
        }
        for(int row=0;row<3;row++)for(int col=0;col<9;col++)
            addSlot(new Slot(inv,9+row*9+col,8+col*18,98+row*18));
        for(int col=0;col<9;col++)
            addSlot(new Slot(inv,col,8+col*18,156));
    }
    @Override public boolean stillValid(Player player){
        if(chest==null || chest.getLevel()==null || chest.isRemoved() ||
           !chest.canAccess(player))return false;
        BlockPos pos=chest.getBlockPos();
        return chest.getLevel().hasChunkAt(pos)
            && chest.getLevel().getBlockEntity(pos)==chest
            && player.distanceToSqr(pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5)<=64;
    }
    @Override public void clicked(int slot,int button,ClickType type,Player player){
        if(slot>=RUNE_FIRST && slot<RUNE_FIRST+3){
            if(!stillValid(player) || player.level().isClientSide)return;
            if(type!=ClickType.PICKUP || button!=0)return;
            // Original ghost slot: deposit COPY of one rune without
            // changing the actual cursor stack or player inventory.
            ItemStack cursor=getCarried();
            if(cursor.isEmpty()){
                chest.getInventory().setStackInSlot(slot,ItemStack.EMPTY);
            } else if(cursor.getItem() instanceof ColoredRuneItem){
                ItemStack copy=cursor.copy();copy.setCount(1);
                chest.getInventory().setStackInSlot(slot,copy);
            }
            broadcastChanges();
            return;
        }
        if(!stillValid(player))return;
        super.clicked(slot,button,type,player);
    }
    @Override public ItemStack quickMoveStack(Player player,int slotIndex){
        if(!stillValid(player) || slotIndex<0 || slotIndex>=slots.size() ||
           (slotIndex>=RUNE_FIRST && slotIndex<PLAYER_FIRST))return ItemStack.EMPTY;
        Slot slot=slots.get(slotIndex);
        if(!slot.hasItem() || !slot.mayPickup(player))return ItemStack.EMPTY;
        ItemStack remaining=slot.getItem(),copy=remaining.copy();
        if(slotIndex<STORAGE) {
            if(!moveItemStackTo(remaining,PLAYER_FIRST,PLAYER_END,true))
                return ItemStack.EMPTY;
        } else if(slotIndex>=PLAYER_FIRST) {
            if(!moveItemStackTo(remaining,0,STORAGE,false))
                return ItemStack.EMPTY;
        } else return ItemStack.EMPTY;
        if(remaining.isEmpty())slot.set(ItemStack.EMPTY);else slot.setChanged();
        if(remaining.getCount()==copy.getCount())return ItemStack.EMPTY;
        slot.onTake(player,remaining);
        return copy;
    }
}
""")

create("client/gui/EclipseKeystoneChestScreen.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

/** Original 1.10.2 Keystone Chest GUI atlas, no generated fake layout. */
public final class EclipseKeystoneChestScreen
      extends AbstractContainerScreen<EclipseKeystoneChestMenu> {
    private static final ResourceLocation BACKGROUND=new ResourceLocation(
        "arsmagicalegacy","textures/gui/keystone_chest.png");
    public EclipseKeystoneChestScreen(EclipseKeystoneChestMenu menu,
                  Inventory inventory,Component title){
        super(menu,inventory,title);
        imageWidth=176;imageHeight=178;
        inventoryLabelY=84;
    }
    @Override protected void renderBg(GuiGraphics graphics,float tick,int x,int y){
        graphics.blit(BACKGROUND,leftPos,topPos,0,0,imageWidth,imageHeight);
    }
    @Override public void render(GuiGraphics graphics,int x,int y,float tick){
        renderBackground(graphics);
        super.render(graphics,x,y,tick);
        renderTooltip(graphics,x,y);
    }
}
""")

patch("common/init/AMMenuTypes.java",
'    RegistryObject<MenuType<SpellBookMenu>>        SPELL_BOOK',
'    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestMenu>> KEYSTONE_CHEST = AMRegistries.MENU_TYPES.register("keystone_chest", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestMenu::new));\n    RegistryObject<MenuType<SpellBookMenu>>        SPELL_BOOK')
patch("client/ClientInit.java",
'        MenuScreens.register(AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),\n             com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseFlickerHabitatScreen::new);',
'        MenuScreens.register(AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),\n             com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseFlickerHabitatScreen::new);\n        MenuScreens.register(AMMenuTypes.KEYSTONE_CHEST.get(),\n            com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneChestScreen::new);')

# Original Chest uses a "ghost rune" slot, not actual expendable items.
# Deleting the chest must drop only 27 physical inventory stacks; the
# three ghost rune templates are used solely to describe access key.
patch("common/block/keystone/EclipseKeystoneChestBlock.java",
'            for(int slot=0;slot<EclipseKeystoneChestBlockEntity.TOTAL;slot++){',
'            for(int slot=0;slot<EclipseKeystoneChestBlockEntity.STORAGE;slot++){')

# Original KeystoneUtilities: a matching key from any inventory slot
# allows BREAK; a missing key denies BreakEvent.
patch("common/block/keystone/EclipseKeystoneBreakProtection.java",
'        if(!event.getState().is(AMBlocks.KEYSTONE_RECEPTACLE.get()))return;',
'''        if(event.getState().is(AMBlocks.KEYSTONE_CHEST.get())) {
            var player=event.getPlayer();
            if(player!=null && !player.level().isClientSide()
                && player.level().getBlockEntity(event.getPos())
                    instanceof EclipseKeystoneChestBlockEntity chest
                && !chest.canAccess(player)) {
                event.setCanceled(true);
                player.displayClientMessage(Component.translatable(
                    "message.arsmagicalegacy.keystone_chest_locked"),true);
            }
            return;
        }
        if(!event.getState().is(AMBlocks.KEYSTONE_RECEPTACLE.get()))return;''')

# Original 1.10.2 texture is 256x256; game screen uses 176x178 region.
archive=Path(__file__).resolve().parent/"assets/original_cp7_keystone_chest_gui.b64"
png=base64.b64decode(archive.read_text(encoding="ascii"))
if hashlib.sha256(png).hexdigest()!="986418362322cae20388553d338701069ff07aea60265b2494e674810cc3c89b":
    raise RuntimeError("Original Keystone Chest GUI differs from user's 1.10.2 jar")
dest=root/"src/main/resources/assets/arsmagicalegacy/textures/gui/keystone_chest.png"
dest.parent.mkdir(parents=True,exist_ok=True)
if dest.exists():raise RuntimeError("Keystone chest art already present")
dest.write_bytes(png)
langs=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
if not langs.exists():raise RuntimeError("Upstream language gen source missing")
data=json.loads(langs.read_text(encoding="utf-8"))
data["block.arsmagicalegacy.keystone_chest"]="Keystone Chest"
data["message.arsmagicalegacy.keystone_chest_locked"]="Matching Keystone required"
langs.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.133")!=1:raise RuntimeError("CP7 v1.34 requires v1.33")
props.write_text(s.replace("mod_version=1.5.0-restored.133",
                           "mod_version=1.5.0-restored.134"),encoding="utf-8")
print("CP7 v1.34: original 27 storage + 3 non-consuming ghost rune menu slots, matching-key access/break, GUI atlas")
