#!/usr/bin/env python3
"""CP7 v1.37 – original Door/Trapdoor 3-Ghost-Rune GUI, animated art.

Original 1.10.2 ContainerKeystoneLockable: ghost slots x62/80/98,y8,
player inventory at y40..76 and hotbar y98. Original Door/Trapdoor
models/blockstates ported to Forge 1.20.1, with original 16-frame
animated textures. Client rendering is registered in ClientInit.
"""
from pathlib import Path
import base64,hashlib,json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v137_cp7_lock_gui_original_textures.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def add(rel,code):
    p=base/rel
    if p.exists():
        old=p.read_text(encoding="utf-8")
        expected_class=p.stem
        if not (rel.startswith(("client/gui/","common/block/keystone/"))
                and ("class "+expected_class) in old
                and ("class "+expected_class) in code
                and old.split(";",1)[0]==code.split(";",1)[0]):
            raise RuntimeError("CP7 v137 unexpected Java collision "+rel)
        print("Replacing compatible baseline Keystone Java class:",rel)
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(code,encoding="utf-8")
def patch(rel,old,new):
    p=base/rel;s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("CP7 v137 drift "+rel+" "+repr(old[:95]))
    p.write_text(s.replace(old,new,1),encoding="utf-8")

add("common/block/keystone/EclipseKeystoneLockMenu.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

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

/** 3 non-consuming Rune-ghosts with 36 player slots; all transactions
 * validated on server against the current lock and actual player key.
 */
public final class EclipseKeystoneLockMenu extends AbstractContainerMenu {
    private final EclipseKeystoneLockBlockEntity lock;
    public EclipseKeystoneLockMenu(int id,Inventory player,FriendlyByteBuf buf){
        this(id,player,find(player,buf.readBlockPos()));
    }
    private static EclipseKeystoneLockBlockEntity find(Inventory player,BlockPos pos){
        return player.player.level().getBlockEntity(pos) instanceof
                 EclipseKeystoneLockBlockEntity be ? be : null;
    }
    public EclipseKeystoneLockMenu(int id,Inventory player,EclipseKeystoneLockBlockEntity be){
        super(AMMenuTypes.KEYSTONE_LOCK.get(),id);
        lock=be;
        ItemStackHandler handler=be==null?new ItemStackHandler(3):be.runes();
        for(int i=0;i<3;i++)
            addSlot(new SlotItemHandler(handler,i,62+i*18,8){
                @Override public boolean mayPlace(ItemStack stack){return false;}
                @Override public boolean mayPickup(Player player){return false;}
                @Override public int getMaxStackSize(){return 1;}
            });
        for(int y=0;y<3;y++)for(int x=0;x<9;x++)
            addSlot(new Slot(player,9+y*9+x,8+x*18,40+y*18));
        for(int x=0;x<9;x++)addSlot(new Slot(player,x,8+x*18,98));
    }
    @Override public boolean stillValid(Player player){
        if(lock==null || lock.isRemoved() || lock.getLevel()==null ||
            !lock.canAccess(player))return false;
        BlockPos pos=lock.getBlockPos();
        return lock.getLevel().hasChunkAt(pos) &&
            lock.getLevel().getBlockEntity(pos)==lock &&
            player.distanceToSqr(pos.getX()+.5,pos.getY()+.5,pos.getZ()+.5)<=64;
    }
    @Override public void clicked(int index,int button,ClickType type,Player player){
        if(index>=0 && index<3){
            if(!stillValid(player) || player.level().isClientSide ||
               type!=ClickType.PICKUP || button!=0)return;
            ItemStack held=getCarried();
            if(held.isEmpty())lock.runes().setStackInSlot(index,ItemStack.EMPTY);
            else if(held.getItem() instanceof ColoredRuneItem){
                ItemStack marker=held.copy();marker.setCount(1);
                lock.runes().setStackInSlot(index,marker);
            }
            broadcastChanges();
            return;
        }
        if(!stillValid(player))return;
        super.clicked(index,button,type,player);
    }
    @Override public ItemStack quickMoveStack(Player player,int index){
        if(!stillValid(player) || index<3 || index>=39)return ItemStack.EMPTY;
        Slot slot=slots.get(index);
        if(!slot.hasItem())return ItemStack.EMPTY;
        ItemStack original=slot.getItem(),copy=original.copy();
        boolean moved=index<30
            ?moveItemStackTo(original,30,39,false)
            :moveItemStackTo(original,3,30,false);
        if(!moved)return ItemStack.EMPTY;
        if(original.isEmpty())slot.set(ItemStack.EMPTY);else slot.setChanged();
        if(original.getCount()==copy.getCount())return ItemStack.EMPTY;
        slot.onTake(player,original);
        return copy;
    }
}
""")

add("client/gui/EclipseKeystoneLockScreen.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockMenu;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;

/** Pixel-identical original Keystone Lockable GUI, with three true
 * non-consuming rune ghost slots linked to the server's lock entity.
 */
public final class EclipseKeystoneLockScreen
        extends AbstractContainerScreen<EclipseKeystoneLockMenu> {
    private static final ResourceLocation BACKGROUND=new ResourceLocation(
        "arsmagicalegacy","textures/gui/keystone_lock.png");
    public EclipseKeystoneLockScreen(EclipseKeystoneLockMenu menu,
                     Inventory inventory,Component title){
        super(menu,inventory,title);
        imageWidth=176;imageHeight=122;
        inventoryLabelY=34;
    }
    @Override protected void renderBg(GuiGraphics gui,float time,int mouseX,int mouseY){
        gui.blit(BACKGROUND,leftPos,topPos,0,0,imageWidth,imageHeight);
    }
    @Override public void render(GuiGraphics gui,int x,int y,float time){
        renderBackground(gui);
        super.render(gui,x,y,time);
        renderTooltip(gui,x,y);
    }
}
""")

patch("common/init/AMMenuTypes.java",
 '    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestMenu>> KEYSTONE_CHEST = AMRegistries.MENU_TYPES.register("keystone_chest", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestMenu::new));',
 '    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockMenu>> KEYSTONE_LOCK = AMRegistries.MENU_TYPES.register("keystone_lock", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneLockMenu::new));\n    RegistryObject<MenuType<com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestMenu>> KEYSTONE_CHEST = AMRegistries.MENU_TYPES.register("keystone_chest", () -> IForgeMenuType.create(com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneChestMenu::new));')
patch("client/ClientInit.java",
'        MenuScreens.register(AMMenuTypes.KEYSTONE_CHEST.get(),\n            com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneChestScreen::new);',
'        MenuScreens.register(AMMenuTypes.KEYSTONE_CHEST.get(),\n            com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneChestScreen::new);\n        MenuScreens.register(AMMenuTypes.KEYSTONE_LOCK.get(),\n            com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneLockScreen::new);')

assets=root/"src/main/resources/assets/arsmagicalegacy"
arch=Path(__file__).resolve().parent/"assets"
textures=[
 ("original_cp7_keystone_lockable_gui.b64","textures/gui/keystone_lock.png",
  "55f9ae996443d8ad6d01b5da56ab12cc97e3411d8e27161287cb4749006d8005"),
 ("original_cp7_keystone_door_lower.b64","textures/block/keystone_door_lower.png",
  "0355ddd81ba03a88936d68598559d047a8b19e34fea8ea2a5ccc21eadd65103a"),
 ("original_cp7_keystone_door_upper.b64","textures/block/keystone_door_upper.png",
  "d52aff7e949c293745c2933a0bcaa07a1862325c7b5567de87d9d95ddda3ef29"),
 ("original_cp7_keystone_trapdoor.b64","textures/block/keystone_trapdoor.png",
  "53cc950858e5f3db509d536085ec73a59bdfe94c1694aaea9885d6539c171606")
]
for source,rel,digest in textures:
    content=base64.b64decode((arch/source).read_text(encoding="ascii"))
    if hashlib.sha256(content).hexdigest()!=digest:raise RuntimeError("Original AM2 image hash mismatch: "+rel)
    dst=assets/rel
    if dst.exists():
        prior=dst.read_bytes()
        if not prior.startswith(bytes((137,80,78,71,13,10,26,10))):
            raise RuntimeError("Existing CP7 texture is not PNG "+rel)
        print("Replacing baseline Keystone texture with SHA-verified original:",rel)
    dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(content)
    if rel.startswith("textures/block/"):
        dst.with_suffix(dst.suffix+".mcmeta").write_text(
            json.dumps({"animation":{"frametime":2}})+"\n",encoding="utf-8")
def put(rel,obj):
    p=assets/rel
    if p.exists():
        previous=json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(previous,dict):raise RuntimeError("Invalid existing Keystone model "+rel)
        print("Replacing valid baseline Keystone model JSON:",rel)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")

# Modern Mojang geometry parents retain AM2 texture positions.
doorParents={
 "keystone_door_bottom":"minecraft:block/door_bottom_left",
 "keystone_door_bottom_rh":"minecraft:block/door_bottom_right",
 "keystone_door_top":"minecraft:block/door_top_left",
 "keystone_door_top_rh":"minecraft:block/door_top_right"
}
for name,parent in doorParents.items():
    put("models/block/"+name+".json",{
        "parent":parent,
        "textures":{"bottom":"arsmagicalegacy:block/keystone_door_lower",
                    "top":"arsmagicalegacy:block/keystone_door_upper"}})
for part in ("bottom","top","open"):
    put("models/block/keystone_trapdoor_"+part+".json",{
        "parent":"minecraft:block/template_orientable_trapdoor_"+part,
        "textures":{"texture":"arsmagicalegacy:block/keystone_trapdoor"}})
# 64 original orientation combinations; powered is cosmetic.
directions={"east":0,"south":90,"west":180,"north":270}
door={}
for half in ("lower","upper"):
    for hinge in ("left","right"):
        for opened in (False,True):
            for facing,angle in directions.items():
                model="keystone_door_"+("bottom" if half=="lower" else "top")
                if hinge=="right":model+="_rh"
                rotate=angle
                if opened:
                    if hinge=="left":
                        model="keystone_door_"+("bottom" if half=="lower" else "top")+"_rh"
                        rotate=(angle+90)%360
                    else:
                        model="keystone_door_"+("bottom" if half=="lower" else "top")
                        rotate=(angle+270)%360
                for powered in (False,True):
                    key=f"facing={facing},half={half},hinge={hinge},open={str(opened).lower()},powered={str(powered).lower()}"
                    entry={"model":"arsmagicalegacy:block/"+model}
                    if rotate:entry["y"]=rotate
                    door[key]=entry
put("blockstates/keystone_door.json",{"variants":door})
trap={}
for half in ("bottom","top"):
    for opened in (False,True):
        for facing in ("north","south","east","west"):
            model="keystone_trapdoor_"+("open" if opened else half)
            rotate={"north":0,"south":180,"east":90,"west":270}[facing] if opened else 0
            for powered in (False,True):
                key=f"facing={facing},half={half},open={str(opened).lower()},powered={str(powered).lower()}"
                value={"model":"arsmagicalegacy:block/"+model}
                if rotate:value["y"]=rotate
                trap[key]=value
put("blockstates/keystone_trapdoor.json",{"variants":trap})
put("models/item/keystone_door.json",{"parent":"arsmagicalegacy:block/keystone_door_bottom"})
put("models/item/keystone_trapdoor.json",{"parent":"arsmagicalegacy:block/keystone_trapdoor_bottom"})
recipe_root=root/"src/main/resources/data/arsmagicalegacy"
for target in ("keystone_door","keystone_trapdoor"):
    path=recipe_root/"loot_tables/blocks"/(target+".json")
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        previous=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(previous,dict):raise RuntimeError("Invalid existing CP7 loot "+str(path))
        print("Replacing baseline Keystone loot with original drop rules:",target)
    # Double-height DoorBlock must drop the item from LOWER only.
    # Otherwise vanilla upper/lower destruction may double the drop.
    conditions=[{"condition":"minecraft:survives_explosion"}]
    if target=="keystone_door":
        conditions.append({"condition":"minecraft:block_state_property",
          "block":"arsmagicalegacy:keystone_door",
          "properties":{"half":"lower"}})
    path.write_text(json.dumps({"type":"minecraft:block","pools":[{
        "rolls":1,"entries":[{"type":"minecraft:item","name":"arsmagicalegacy:"+target}],
        "conditions":conditions}]},indent=2)+"\n",encoding="utf-8")
lang=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
ls=json.loads(lang.read_text(encoding="utf-8"))
ls["block.arsmagicalegacy.keystone_door"]="Keystone Door"
ls["block.arsmagicalegacy.keystone_trapdoor"]="Keystone Trapdoor"
ls["message.arsmagicalegacy.keystone_lock_denied"]="A matching Keystone is required"
lang.write_text(json.dumps(ls,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
v=root/"gradle.properties";s=v.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.136")!=1:raise RuntimeError("CP7 v1.37 requires v1.36")
v.write_text(s.replace("mod_version=1.5.0-restored.136",
                       "mod_version=1.5.0-restored.137"),encoding="utf-8")
print("CP7 v1.37: original 3-ghost-slot door/trapdoor GUI, full animated 1.10.2 PNG assets, modern 64/32-state Mojang models")
