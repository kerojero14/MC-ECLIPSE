#!/usr/bin/env python3
"""CP6 v1.22: original one-slot Habitat GUI with real server-side Forge menu.

Historical TileEntityFlickerHabitat/ContainerFlickerHabitat:
one slot x79 y47, GUI 176x166. The original GUI art is already archived
in repo assets/original_flicker_habitat_gui.b64.
"""
from pathlib import Path
import base64,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v122_cp6_habitat_gui_menu.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def add(path,src):
    p=java/path
    if p.exists():raise RuntimeError("v122 would overwrite "+str(p))
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(src,encoding="utf-8")
def patch(path,a,b):
    p=java/path;s=p.read_text(encoding="utf-8")
    if s.count(a)!=1:raise RuntimeError("v122 source drift "+str(p)+" count="+str(s.count(a)))
    p.write_text(s.replace(a,b,1),encoding="utf-8")
add("common/block/flicker/EclipseFlickerHabitatMenu.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.items.ItemStackHandler;
import net.minecraftforge.items.SlotItemHandler;

/** Historical ContainerFlickerHabitat: one Focus/Jar slot at 79,47,
 * followed by standard 36 player slots; server validates all mutations.
 */
public final class EclipseFlickerHabitatMenu extends AbstractContainerMenu {
    private final FlickerHabitatBlockEntity owner;
    private final ItemStackHandler inventory;
    public EclipseFlickerHabitatMenu(int id,Inventory player,FriendlyByteBuf buf){
        this(id,player,resolve(player,buf.readBlockPos()));
    }
    private static FlickerHabitatBlockEntity resolve(Inventory inv,BlockPos pos){
        return inv.player.level().getBlockEntity(pos) instanceof FlickerHabitatBlockEntity be
            ? be : null;
    }
    public EclipseFlickerHabitatMenu(int id,Inventory player,FlickerHabitatBlockEntity be){
        super(AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),id);
        owner=be;
        inventory=be!=null ? be.getOriginalOperatorSlot():new ItemStackHandler(1);
        addSlot(new SlotItemHandler(inventory,0,79,47));
        for(int y=0;y<3;y++)
            for(int x=0;x<9;x++)
                addSlot(new Slot(player,9+y*9+x,8+x*18,84+y*18));
        for(int x=0;x<9;x++)addSlot(new Slot(player,x,8+x*18,142));
    }
    @Override public boolean stillValid(Player player){
        if(owner==null || owner.isRemoved() || owner.getLevel()==null)return false;
        BlockPos at=owner.getBlockPos();
        return owner.getLevel().hasChunkAt(at) &&
            owner.getLevel().getBlockEntity(at)==owner &&
            player.distanceToSqr(at.getX()+.5,at.getY()+.5,at.getZ()+.5)<=64.0D;
    }
    @Override public ItemStack quickMoveStack(Player player,int index){
        if(index<0 || index>=slots.size())return ItemStack.EMPTY;
        Slot slot=slots.get(index);
        if(!slot.hasItem())return ItemStack.EMPTY;
        ItemStack stack=slot.getItem(), original=stack.copy();
        if(index==0){
            if(!moveItemStackTo(stack,1,37,true))return ItemStack.EMPTY;
        } else if(slots.get(0).mayPlace(stack)){
            if(!moveItemStackTo(stack,0,1,false))return ItemStack.EMPTY;
        } else if(index>=1 && index<28){
            if(!moveItemStackTo(stack,28,37,false))return ItemStack.EMPTY;
        } else if(index>=28 && index<37){
            if(!moveItemStackTo(stack,1,28,false))return ItemStack.EMPTY;
        } else return ItemStack.EMPTY;
        if(stack.isEmpty())slot.set(ItemStack.EMPTY);else slot.setChanged();
        if(stack.getCount()==original.getCount())return ItemStack.EMPTY;
        slot.onTake(player,stack);
        return original;
    }
}
""")
add("client/gui/EclipseFlickerHabitatScreen.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerHabitatMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

/** Original AM2 Flicker Habitat background with actual one-item menu. */
public final class EclipseFlickerHabitatScreen extends AbstractContainerScreen<EclipseFlickerHabitatMenu> {
    private static final ResourceLocation BACKGROUND=
        new ResourceLocation("arsmagicalegacy","textures/gui/flicker_habitat.png");
    public EclipseFlickerHabitatScreen(EclipseFlickerHabitatMenu menu,
            Inventory inventory,Component title){
        super(menu,inventory,title);
        imageWidth=176;imageHeight=166;
    }
    @Override protected void renderBg(GuiGraphics graphics,float partialTicks,int mouseX,int mouseY){
        graphics.blit(BACKGROUND,leftPos,topPos,0,0,imageWidth,imageHeight);
    }
    @Override public void render(GuiGraphics graphics,int mouseX,int mouseY,float tick){
        renderBackground(graphics);
        super.render(graphics,mouseX,mouseY,tick);
        renderTooltip(graphics,mouseX,mouseY);
    }
}
""")
patch("common/block/flicker/FlickerHabitatBlockEntity.java",
"""public final class FlickerHabitatBlockEntity extends BlockEntity {""",
"""public final class FlickerHabitatBlockEntity extends BlockEntity implements net.minecraft.world.MenuProvider {
    @Override public net.minecraft.network.chat.Component getDisplayName(){
        return net.minecraft.network.chat.Component.translatable("block.arsmagicalegacy.flicker_habitat");
    }
    @org.jetbrains.annotations.Nullable @Override
    public net.minecraft.world.inventory.AbstractContainerMenu createMenu(int id,
        net.minecraft.world.entity.player.Inventory inventory,
        net.minecraft.world.entity.player.Player player){
        return new EclipseFlickerHabitatMenu(id,inventory,this);
    }""")
patch("common/init/AMMenuTypes.java",
"""    RegistryObject<MenuType<InscriptionTableMenu>> INSCRIPTION_TABLE""",
"""    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerHabitatMenu>> ECLIPSE_FLICKER_HABITAT = AMRegistries.MENU_TYPES.register("flicker_habitat", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerHabitatMenu::new));
    RegistryObject<MenuType<InscriptionTableMenu>> INSCRIPTION_TABLE""")
patch("client/ClientInit.java",
"""        MenuScreens.register(AMMenuTypes.INSCRIPTION_TABLE.get(), InscriptionTableScreen::new);""",
"""        MenuScreens.register(AMMenuTypes.INSCRIPTION_TABLE.get(), InscriptionTableScreen::new);
        MenuScreens.register(AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),
             com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseFlickerHabitatScreen::new);""")
patch("common/block/flicker/FlickerBlock.java",
"""        if (held.isEmpty()) {
            if (!level.isClientSide()) player.displayClientMessage(
                Component.translatable("message.arsmagicalegacy.flicker_current",
                    FlickerFocusItem.operatorName(habitat.getOperatorMode())),true);
            return InteractionResult.sidedSuccess(level.isClientSide());
        }""",
"""        if (held.isEmpty()) {
            if (!level.isClientSide() && player instanceof net.minecraft.server.level.ServerPlayer server)
                net.minecraftforge.network.NetworkHooks.openScreen(server,habitat,
                    buf->buf.writeBlockPos(pos));
            return InteractionResult.sidedSuccess(level.isClientSide());
        }""")
art=root/"src/main/resources/assets/arsmagicalegacy/textures/gui/flicker_habitat.png"
art.parent.mkdir(parents=True,exist_ok=True)
if art.exists():raise RuntimeError("original Habitat texture already exists")
blob=base64.b64decode((Path(__file__).resolve().parent/"assets/original_flicker_habitat_gui.b64").read_text(encoding="ascii"))
if not blob.startswith(b"\x89PNG\r\n\x1a\n"):raise RuntimeError("broken Habitat image")
art.write_bytes(blob)
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.121")!=1:raise RuntimeError("CP6 v1.22 must follow v1.21")
props.write_text(v.replace("mod_version=1.5.0-restored.121",
                           "mod_version=1.5.0-restored.122"),encoding="utf-8")
print("CP6 v1.22: real registered Habitat menu, server-authorized 1-slot handling, original GUI atlas, client screen; Forge unrun")
