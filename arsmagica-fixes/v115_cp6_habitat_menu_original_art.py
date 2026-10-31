#!/usr/bin/env python3
"""CP6 v1.15: faithful one-slot Habitat menu, original GUI and jar art.

Applies AFTER v1.13 (real slot/Jar) and v1.14 (real Lure/Entity).
Legacy jar/focus right click still works; empty hand opens an actual
server-authorized one-slot menu, not a decorative client-only screen.
"""
from pathlib import Path
import base64, sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v115_cp6_habitat_menu_original_art.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
flicker=base/"common/block/flicker"
hab=flicker/"FlickerHabitatBlockEntity.java"
block=flicker/"FlickerBlock.java"
reg=base/"common/init/AMMenuTypes.java"
client=base/"client/ClientInit.java"
creative=base/"common/init/EclipseOriginalCreativeVisibility.java"
renderer=base/"client/EclipseFlickerRenderRegistration.java"

def patch(path,old,new):
    txt=path.read_text(encoding="utf-8")
    if txt.count(old)!=1:
        raise RuntimeError("CP6 v1.15 source drift "+str(path)+" anchor count="+str(txt.count(old))+" "+old[:100])
    path.write_text(txt.replace(old,new,1),encoding="utf-8")
def put(rel,source):
    path=base/rel
    if path.exists():raise RuntimeError("CP6 v1.15 already has "+str(path))
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(source,encoding="utf-8")

# IMPORTANT: Forge ItemStackHandler automatically invokes onContentsChanged;
# Container operations delegate to the same persistent one-slot backend.
patch(hab,
    "public final class FlickerHabitatBlockEntity extends BlockEntity {",
    "public final class FlickerHabitatBlockEntity extends BlockEntity\n"
    "    implements net.minecraft.world.Container, net.minecraft.world.MenuProvider {")
patch(hab,
    "    private int operatorMode = 0;",
    """    private int operatorMode = 0;
    @Override public int getContainerSize(){return 1;}
    @Override public boolean isEmpty(){return control.getStackInSlot(0).isEmpty();}
    @Override public ItemStack getItem(int index){
        return index==0 ? control.getStackInSlot(0) : ItemStack.EMPTY;
    }
    @Override public ItemStack removeItem(int index,int count){
        return index==0 && count>0 ? control.extractItem(0,count,false) : ItemStack.EMPTY;
    }
    @Override public ItemStack removeItemNoUpdate(int index){
        return index==0 ? control.extractItem(0,1,false) : ItemStack.EMPTY;
    }
    @Override public void setItem(int index,ItemStack stack){
        if(index!=0)return;
        if(!stack.isEmpty()&&!control.isItemValid(0,stack))return;
        ItemStack installed=stack.copy();
        if(!installed.isEmpty())installed.setCount(1);
        control.setStackInSlot(0,installed);
    }
    @Override public boolean canPlaceItem(int index,ItemStack stack){
        return index==0 && control.isItemValid(0,stack);
    }
    @Override public boolean stillValid(net.minecraft.world.entity.player.Player player){
        return level!=null && level.getBlockEntity(worldPosition)==this
            && player.distanceToSqr(worldPosition.getX()+0.5,
                                    worldPosition.getY()+0.5,
                                    worldPosition.getZ()+0.5)<=64.0;
    }
    @Override public void clearContent(){control.setStackInSlot(0,ItemStack.EMPTY);}
    @Override public net.minecraft.network.chat.Component getDisplayName(){
        return net.minecraft.network.chat.Component.literal("Flicker Habitat");
    }
    @Override public net.minecraft.world.inventory.AbstractContainerMenu createMenu(
            int id, net.minecraft.world.entity.player.Inventory inv,
            net.minecraft.world.entity.player.Player player){
        return new EclipseFlickerHabitatMenu(id,inv,this);
    }""")
# Operator is driven by a real focus in the installed slot. A jar can be
# stored without silently selecting an unrelated operator.
put("common/block/flicker/EclipseFlickerHabitatMenu.java", r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;

/** Original ContainerFlickerHabitat: precisely ONE machine slot, 79/47,
 * max stack 1; usual 27 player + 9 hotbar inventory slots.
 * All slot mutation is vanilla server ContainerMenu authority.
 */
public final class EclipseFlickerHabitatMenu extends AbstractContainerMenu {
    private final Container habitat;
    public EclipseFlickerHabitatMenu(int id,Inventory player){
        this(id,player,new SimpleContainer(1));
    }
    public EclipseFlickerHabitatMenu(int id,Inventory player,Container habitat){
        super(AMMenuTypes.FLICKER_HABITAT.get(),id);
        checkContainerSize(habitat,1);
        this.habitat=habitat;
        habitat.startOpen(player.player);
        addSlot(new Slot(habitat,0,79,47){
            @Override public boolean mayPlace(ItemStack stack){
                return habitat.canPlaceItem(0,stack)
                    || (habitat instanceof SimpleContainer
                        && (stack.getItem() instanceof FlickerFocusItem
                            || EclipseFlickerJarItem.isJar(stack)));
            }
            @Override public int getMaxStackSize(){return 1;}
        });
        for(int row=0;row<3;row++)
            for(int col=0;col<9;col++)
                addSlot(new Slot(player,9+row*9+col,8+18*col,84+18*row));
        for(int col=0;col<9;col++)
            addSlot(new Slot(player,col,8+18*col,142));
    }
    @Override public boolean stillValid(Player player){
        return habitat.stillValid(player);
    }
    @Override public ItemStack quickMoveStack(Player player,int index){
        if(index<0||index>=slots.size())return ItemStack.EMPTY;
        Slot slot=slots.get(index);
        if(!slot.hasItem())return ItemStack.EMPTY;
        ItemStack current=slot.getItem();
        ItemStack snapshot=current.copy();
        if(index==0){
            if(!moveItemStackTo(current,1,slots.size(),true))
                return ItemStack.EMPTY;
        }else{
            if(!slots.get(0).mayPlace(current)
                ||!moveItemStackTo(current,0,1,false))
                return ItemStack.EMPTY;
        }
        if(current.isEmpty())slot.set(ItemStack.EMPTY);
        else slot.setChanged();
        slot.onTake(player,current);
        return snapshot;
    }
    @Override public void removed(Player player){
        super.removed(player);
        habitat.stopOpen(player);
    }
}
""")
put("client/gui/EclipseFlickerHabitatScreen.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerHabitatMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

/** Original 1.10.2 GUI atlas, with original single slot at 79/47.
 * Historical artwork is copied verbatim from the user-supplied JAR.
 */
public final class EclipseFlickerHabitatScreen
        extends AbstractContainerScreen<EclipseFlickerHabitatMenu> {
    private static final ResourceLocation BACKGROUND =
        new ResourceLocation("arsmagicalegacy","textures/gui/flicker_habitat.png");
    public EclipseFlickerHabitatScreen(EclipseFlickerHabitatMenu menu,
                                     Inventory player,Component title){
        super(menu,player,title);
        imageWidth=176;
        imageHeight=166;
    }
    @Override protected void renderBg(GuiGraphics graphics,float partialTick,
                                      int mouseX,int mouseY){
        graphics.blit(BACKGROUND,leftPos,topPos,0,0,176,166,256,256);
    }
    @Override public void render(GuiGraphics graphics,int mouseX,int mouseY,
                                float partialTick){
        renderBackground(graphics);
        super.render(graphics,mouseX,mouseY,partialTick);
        renderTooltip(graphics,mouseX,mouseY);
    }
}
""")
patch(reg,
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchMenu;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchMenu;\n'
    'import com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker.EclipseFlickerHabitatMenu;')
patch(reg,
    '    RegistryObject<MenuType<EclipseMagiciansWorkbenchMenu>> MAGICIANS_WORKBENCH = AMRegistries.MENU_TYPES.register("magicians_workbench", () -> new MenuType<>(EclipseMagiciansWorkbenchMenu::new,FeatureFlags.DEFAULT_FLAGS));',
    '    RegistryObject<MenuType<EclipseMagiciansWorkbenchMenu>> MAGICIANS_WORKBENCH = AMRegistries.MENU_TYPES.register("magicians_workbench", () -> new MenuType<>(EclipseMagiciansWorkbenchMenu::new,FeatureFlags.DEFAULT_FLAGS));\n'
    '    RegistryObject<MenuType<EclipseFlickerHabitatMenu>> FLICKER_HABITAT = AMRegistries.MENU_TYPES.register("flicker_habitat", () -> new MenuType<>(EclipseFlickerHabitatMenu::new,FeatureFlags.DEFAULT_FLAGS));')
patch(client,
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseMagiciansWorkbenchScreen;',
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseMagiciansWorkbenchScreen;\n'
    'import com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseFlickerHabitatScreen;')
patch(client,
    '        MenuScreens.register(AMMenuTypes.MAGICIANS_WORKBENCH.get(), EclipseMagiciansWorkbenchScreen::new);',
    '        MenuScreens.register(AMMenuTypes.MAGICIANS_WORKBENCH.get(), EclipseMagiciansWorkbenchScreen::new);\n'
    '        MenuScreens.register(AMMenuTypes.FLICKER_HABITAT.get(), EclipseFlickerHabitatScreen::new);')
# The actual server tile is opened with ServerPlayer + Forge networking, not
# a locally constructed client-side menu. Shift+empty still extracts item.
patch(block,
    '                if (!level.isClientSide()) player.displayClientMessage(\n'
    '                    Component.translatable("message.arsmagicalegacy.flicker_current", FlickerFocusItem.operatorName(habitat.getOperatorMode())), true);',
    '                if (!level.isClientSide() && player instanceof net.minecraft.server.level.ServerPlayer server)\n'
    '                    net.minecraftforge.network.NetworkHooks.openScreen(server,habitat,pos);')
# Show genuine working jar item in Creative alongside already-present Focus.
patch(creative,
    '            event.accept(AMItems.MONSTER_FOCUS);',
    '            event.accept(AMItems.MONSTER_FOCUS);\n'
    '            event.accept(AMItems.FLICKER_JAR);')
# The Bat renderer is compatible with our Flicker entity (a Bat subclass).
# Adjust the Java generic adapter: EntityRendererProvider<Flicker> cannot
# directly accept EntityRendererProvider<Bat> without an explicit bound cast.
patch(renderer,
    '        event.registerEntityRenderer(AMEntities.ECLIPSE_FLICKER.get(),BatRenderer::new);',
    '        event.registerEntityRenderer(AMEntities.ECLIPSE_FLICKER.get(),\n'
    '            ctx -> {\n'
    '                @SuppressWarnings({"rawtypes","unchecked"})\n'
    '                net.minecraft.client.renderer.entity.EntityRenderer<com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseFlickerEntity> adapted =\n'
    '                    (net.minecraft.client.renderer.entity.EntityRenderer) new BatRenderer(ctx);\n'
    '                return adapted;\n'
    '            });')

# Exact historical art from user-provided ArsMagica2-1.10.2-1.5.1-19.jar,
# previously archived as base64 under arsmagica-fixes/assets.
asset_source=Path(__file__).resolve().parent/"assets"
for archive,target in (
    ("original_flicker_habitat_gui.b64",
     "src/main/resources/assets/arsmagicalegacy/textures/gui/flicker_habitat.png"),
    ("original_flickerjar_bottle_frame0.b64",
     "src/main/resources/assets/arsmagicalegacy/textures/item/flicker_jar.png"),
):
    out=root/target
    if out.exists():raise RuntimeError("CP6 art file collision: "+str(out))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_bytes(base64.b64decode((asset_source/archive).read_text(encoding="ascii").strip(),validate=True))
# v1.13 generated a temporary Minecraft bottle model; point to exact
# archived original Flicker Jar bottle PNG instead.
model=root/"src/main/resources/assets/arsmagicalegacy/models/item/flicker_jar.json"
if not model.exists():raise RuntimeError("CP6 jar model missing")
model.write_text('{"parent":"minecraft:item/generated","textures":{"layer0":"arsmagicalegacy:item/flicker_jar"}}\n',encoding="utf-8")
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.114")!=1:
    raise RuntimeError("v1.15 must follow v1.14")
props.write_text(v.replace("mod_version=1.5.0-restored.114",
                            "mod_version=1.5.0-restored.115"),encoding="utf-8")
print("PASS CP6 v1.15: original one-slot ContainerMenu/Screen, real Forge server GUI, creative Jar, real archived GUI/jar textures, compatible Bat renderer")
