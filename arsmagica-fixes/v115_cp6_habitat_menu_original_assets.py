#!/usr/bin/env python3
"""CP6 v1.15: real historical 1-slot Flicker Habitat GUI and original art.

Create Forge MenuType/AbstractContainerMenu, player inventory, one focus-or-jar
machine SlotItemHandler, shift-click, network-authorized menu opening and
client-side screen. Restores exact user-provided 1.10.2 GUI sprite and first
jar animation frame (pixel-identical, with SHA256 verification).
"""
from pathlib import Path
import sys
import base64
import hashlib
import json
if len(sys.argv)!=2:raise SystemExit(
    "Usage: v115_cp6_habitat_menu_original_assets.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
menu=base/"common/block/flicker/EclipseFlickerHabitatMenu.java"
screen=base/"client/gui/EclipseFlickerHabitatScreen.java"
registrar=base/"client/EclipseFlickerHabitatClientRegistration.java"
types=base/"common/init/AMMenuTypes.java"
block=base/"common/block/flicker/FlickerBlock.java"
for f in (menu,screen,registrar):
    if f.exists():raise RuntimeError("v1.15 target exists "+str(f))
    f.parent.mkdir(parents=True,exist_ok=True)
def patch(path,before,after):
    data=path.read_text(encoding="utf-8")
    if data.count(before)!=1:
        raise RuntimeError(f"v1.15 anchor drift in {path} count={data.count(before)}: {before[:90]!r}")
    path.write_text(data.replace(before,after,1),encoding="utf-8")

menu.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import net.minecraft.core.BlockPos;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.items.IItemHandler;
import net.minecraftforge.items.SlotItemHandler;

/** Forge 1.20.1 authoritative 1-slot Flicker Habitat menu.
 * Historical ContainerFlickerHabitat: machine slot (79,47), player
 * inventory at (8,84), action bar at (8,142), max stack 1.
 */
public final class EclipseFlickerHabitatMenu extends AbstractContainerMenu {
    private static final int MACHINE=1;
    private static final int INVENTORY=36;
    private final FlickerHabitatBlockEntity habitat;
    public EclipseFlickerHabitatMenu(int id, Inventory inventory,FriendlyByteBuf data){
        this(id,inventory,(FlickerHabitatBlockEntity)inventory.player.level()
            .getBlockEntity(data.readBlockPos()));
    }
    public EclipseFlickerHabitatMenu(int id,Inventory inventory,
                                    FlickerHabitatBlockEntity habitat){
        super(AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),id);
        if(habitat==null)throw new IllegalStateException("Missing Flicker Habitat");
        this.habitat=habitat;
        IItemHandler itemHandler=habitat.getCapability(ForgeCapabilities.ITEM_HANDLER)
            .orElseThrow(IllegalStateException::new);
        addSlot(new SlotItemHandler(itemHandler,0,79,47));
        for(int row=0;row<3;row++)
            for(int col=0;col<9;col++)
                addSlot(new Slot(inventory,9+row*9+col,8+col*18,84+row*18));
        for(int hotbar=0;hotbar<9;hotbar++)
            addSlot(new Slot(inventory,hotbar,8+hotbar*18,142));
    }
    @Override public boolean stillValid(Player player){
        var level=habitat.getLevel();
        BlockPos pos=habitat.getBlockPos();
        return level!=null && level.getBlockEntity(pos)==habitat
            && player.distanceToSqr(pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5)<=64;
    }
    @Override public ItemStack quickMoveStack(Player player,int index){
        if(index<0 || index>=slots.size() || !stillValid(player))
            return ItemStack.EMPTY;
        Slot slot=slots.get(index);
        if(!slot.hasItem())return ItemStack.EMPTY;
        ItemStack from=slot.getItem();
        ItemStack original=from.copy();
        if(index<MACHINE){
            if(!moveItemStackTo(from,MACHINE,MACHINE+INVENTORY,true))
                return ItemStack.EMPTY;
        }else{
            if(!moveItemStackTo(from,0,MACHINE,false))
                return ItemStack.EMPTY;
        }
        if(from.isEmpty())slot.set(ItemStack.EMPTY);
        else slot.setChanged();
        if(from.getCount()==original.getCount())return ItemStack.EMPTY;
        slot.onTake(player,from);
        return original;
    }
}
""",encoding="utf-8")

screen.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerHabitatMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

/** Historical 256x256 AM2 FlickerHabitat.png with original 1-slot placement. */
public final class EclipseFlickerHabitatScreen
        extends AbstractContainerScreen<EclipseFlickerHabitatMenu> {
    private static final ResourceLocation TEXTURE =
        new ResourceLocation("arsmagicalegacy","textures/gui/flicker_habitat.png");
    public EclipseFlickerHabitatScreen(EclipseFlickerHabitatMenu menu,
                                      Inventory inventory,Component name){
        super(menu,inventory,name);
        imageWidth=176;
        imageHeight=166;
    }
    @Override protected void renderBg(GuiGraphics graphics,float partialTick,
                                      int mouseX,int mouseY){
        graphics.blit(TEXTURE,leftPos,topPos,0,0,imageWidth,imageHeight,256,256);
    }
    @Override protected void renderLabels(GuiGraphics graphics,int x,int y){
        graphics.drawString(font,title,8,6,0x404040,false);
        graphics.drawString(font,playerInventoryTitle,8,72,0x404040,false);
    }
    @Override public void render(GuiGraphics graphics,int mouseX,int mouseY,float partialTick){
        renderBackground(graphics);
        super.render(graphics,mouseX,mouseY,partialTick);
        renderTooltip(graphics,mouseX,mouseY);
    }
}
""",encoding="utf-8")

registrar.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.client;

import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseFlickerHabitatScreen;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

@Mod.EventBusSubscriber(modid="arsmagicalegacy",value=Dist.CLIENT,
    bus=Mod.EventBusSubscriber.Bus.MOD)
public final class EclipseFlickerHabitatClientRegistration {
    private EclipseFlickerHabitatClientRegistration(){}
    @SubscribeEvent public static void setup(FMLClientSetupEvent event){
        event.enqueueWork(()->MenuScreens.register(
            AMMenuTypes.ECLIPSE_FLICKER_HABITAT.get(),EclipseFlickerHabitatScreen::new));
    }
}
""",encoding="utf-8")

patch(types,
"    /**\n     * Empty method that is required for classloading",
"""    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerHabitatMenu>>
        ECLIPSE_FLICKER_HABITAT = AMRegistries.MENU_TYPES.register("flicker_habitat",
            () -> IForgeMenuType.create(
                com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerHabitatMenu::new));

    /**
     * Empty method that is required for classloading""")

# Open real server-authorized menu on empty-hand right-click. Shift-empty
# still safely ejects real slot item as installed in v1.13.
patch(block,
"""                if (!level.isClientSide()) player.displayClientMessage(
                    Component.translatable("message.arsmagicalegacy.flicker_current", FlickerFocusItem.operatorName(habitat.getOperatorMode())), true);
                return InteractionResult.sidedSuccess(level.isClientSide());""",
"""                if(!level.isClientSide() && player instanceof net.minecraft.server.level.ServerPlayer sp)
                    net.minecraftforge.network.NetworkHooks.openScreen(sp,
                        new net.minecraft.world.SimpleMenuProvider(
                            (id,inv,p)->new EclipseFlickerHabitatMenu(id,inv,habitat),
                            Component.translatable("block.arsmagicalegacy.flicker_habitat")),
                        pos);
                return InteractionResult.sidedSuccess(level.isClientSide());""")

# Convert archival base64 text files to real PNG resources. Unlike placeholder
# drawings these are byte-for-byte original 1.10.2 GUI/first animation frames.
assets=[
    ("original_flicker_habitat_gui.b64",
     "textures/gui/flicker_habitat.png",
     "83d584da445ca9b0a5d63cf642579f2427da30f9dbfb84d58616915706a90c6c"),
    ("original_flickerjar_bottle_frame0.b64",
     "textures/item/flicker_jar.png",
     "652539917e5ea066f7a6eb49e9773b196ce17df8530d11e0fd5d78ad4e1ebdbb"),
    ("original_flickerjar_flicker_frame0.b64",
     "textures/item/flicker_jar_captured_overlay.png",
     "e9198bed1d34938cbe03faf19aa25c2eed77a085f9215d22e91ea6a8eb895653")]
resource=root/"src/main/resources/assets/arsmagicalegacy"
asset_root=Path(__file__).resolve().parent/"assets"
for asset,where,expected in assets:
    raw=base64.b64decode((asset_root/asset).read_text(encoding="ascii").strip())
    if hashlib.sha256(raw).hexdigest()!=expected:
        raise RuntimeError("CP6 original asset hash mismatch: "+asset)
    destination=resource/where
    destination.parent.mkdir(parents=True,exist_ok=True)
    if destination.exists() and destination.read_bytes()!=raw:
        raise RuntimeError("Existing resource has different content: "+str(destination))
    destination.write_bytes(raw)

item_model=resource/"models/item/flicker_jar.json"
if not item_model.exists():
    raise RuntimeError("Expected v1.13 initial jar model")
item_model.write_text(json.dumps({
    "parent":"minecraft:item/generated",
    "textures":{"layer0":"arsmagicalegacy:item/flicker_jar"}},indent=2)+"\n",
    encoding="utf-8")

props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.114")!=1:
    raise RuntimeError("v1.15 requires v1.14")
props.write_text(v.replace("mod_version=1.5.0-restored.114",
                           "mod_version=1.5.0-restored.115"),encoding="utf-8")
print("CP6 v1.15: one-slot Forge Container/Menu/Screen with original 1.10.2 GUI and jar sprites; full client/runtime validation pending")
