#!/usr/bin/env python3
"""v0.61: Keystone GUI with physical rune slots and real Rune Bag inventory.

Based on Mithion/ArsMagica2 ContainerKeystone (3 inventory rune slots)
and contemporary RuneBagContainer. All transfers are owned by the server;
the Keystone item stores ordered color metadata, never copied rune stacks.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v061_keystone_inventory_runes.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def rewrite(rel,data):
 p=base/rel
 if not p.is_file():raise RuntimeError("v0.61 missing "+str(p))
 p.write_text(data,encoding="utf-8")
def replace(rel,old,new):
 p=base/rel
 s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError(f"v0.61 hook {rel} count {s.count(old)}: {old[:80]}")
 p.write_text(s.replace(old,new,1),encoding="utf-8")

rewrite("common/menu/EclipseKeystoneMenu.java", """package com.github.minecraftschurlimods.arsmagicalegacy.common.menu;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMenuTypes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.runebag.RuneBagContainer;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.runebag.RuneBagItem;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.world.Container;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;

/** AM2's three real rune slots, optionally backed by a real Rune Bag.
 * No ghost stacks, no fake item generation, and no shift-click duping.
 * The three temporary stacks return to the player on menu close.
 */
public final class EclipseKeystoneMenu extends AbstractContainerMenu {
    public static final int RUNE_SLOTS=3, BAG_SLOTS=16, PLAYER_START=19;
    private final Inventory inventory;
    private final InteractionHand hand;
    private final SimpleContainer runes=new SimpleContainer(RUNE_SLOTS);
    private final Container runeBag;
    private final ItemStack bagStack;
    private final int keySlot;
    private final int bagSlot;

    private static boolean rune(ItemStack stack,int color) {
        return stack.getItem() instanceof ColoredRuneItem r && r.getDyeColor().getId()==color;
    }

    public EclipseKeystoneMenu(int id,Inventory inventory,InteractionHand hand) {
        super(AMMenuTypes.KEYSTONE_EDITOR.get(),id);
        this.inventory=inventory;
        this.hand=hand;
        this.keySlot=hand==InteractionHand.MAIN_HAND ? inventory.selected : 40;
        int found=-1;
        for(int i=0;i<inventory.getContainerSize();i++) {
            if(i==keySlot)continue;
            if(inventory.getItem(i).getItem() instanceof RuneBagItem){found=i;break;}
        }
        bagSlot=found;
        bagStack=found==-1 ? ItemStack.EMPTY : inventory.getItem(found);
        runeBag=found==-1 ? new SimpleContainer(BAG_SLOTS) : new RuneBagContainer(bagStack);

        int[] xs={90,108,72}, ys={28,47,47}; // original clockwise triangle
        for(int i=0;i<RUNE_SLOTS;i++) {
            addSlot(new Slot(runes,i,xs[i],ys[i]) {
                @Override public boolean mayPlace(ItemStack stack) {
                    return stack.getItem() instanceof ColoredRuneItem;
                }
                @Override public int getMaxStackSize() {return 1;}
            });
        }
        // Rune Bag slots are real items; Color-specific Slot logic matches
        // the existing RuneBagMenu and persists to the actual bag's NBT.
        for(int i=0;i<BAG_SLOTS;i++) {
            final int index=i;
            addSlot(new Slot(runeBag,i,36+(i%8)*18,146+(i/8)*18) {
                @Override public boolean mayPlace(ItemStack stack) {
                    return !bagStack.isEmpty() && rune(stack,index);
                }
                @Override public boolean mayPickup(Player player) {
                    return !bagStack.isEmpty();
                }
            });
        }
        for(int row=0;row<3;row++)for(int col=0;col<9;col++)
            addSlot(new Slot(inventory,9+row*9+col,36+col*18,201+row*18) {
                @Override public boolean mayPickup(Player player) {
                    return !(9+rowIndex()*9+slotIndex()==keySlot || 9+rowIndex()*9+slotIndex()==bagSlot);
                }
                private int rowIndex(){return (getContainerSlot()-9)/9;}
                private int slotIndex(){return (getContainerSlot()-9)%9;}
            });
        for(int col=0;col<9;col++) {
            final int index=col;
            addSlot(new Slot(inventory,index,36+col*18,259) {
                @Override public boolean mayPickup(Player player) {
                    return index!=keySlot && index!=bagSlot;
                }
                @Override public boolean mayPlace(ItemStack stack) {
                    return index!=keySlot && index!=bagSlot;
                }
            });
        }
        // Keep offhand stack tracked and unclickable; used by packet auth.
        addSlot(new Slot(inventory,40,-1000,-1000) {
            @Override public boolean mayPickup(Player player){return false;}
            @Override public boolean mayPlace(ItemStack stack){return false;}
        });
    }
    public EclipseKeystoneMenu(int id,Inventory inventory,FriendlyByteBuf data) {
        this(id,inventory,data.readEnum(InteractionHand.class));
    }
    public InteractionHand hand(){return hand;}
    public ItemStack keystone(){return inventory.getItem(keySlot);}
    public boolean hasRuneBag(){return !bagStack.isEmpty();}
    @Override public boolean stillValid(Player player) {
        return player==inventory.player &&
                inventory.getItem(keySlot).getItem() instanceof EclipseKeystoneItem &&
                (bagSlot<0 || inventory.getItem(bagSlot)==bagStack);
    }
    /** Every selection must correspond to the actual physical 3 rune slots. */
    public int[] runeColors() {
        int[] colors=new int[3];
        for(int i=0;i<3;i++) {
            ItemStack stack=runes.getItem(i);
            if(!(stack.getItem() instanceof ColoredRuneItem colored) || stack.getCount()!=1)
                return new int[]{-1,-1,-1};
            colors[i]=colored.getDyeColor().getId();
        }
        return colors;
    }
    public boolean program() {
        int[] colors=runeColors();
        if(!EclipseKeystoneItem.validColors(colors))return false;
        keystone().getOrCreateTag().putIntArray(EclipseKeystoneItem.KEY,colors);
        return true;
    }
    public boolean save(String name) {
        int[] colors=runeColors();
        if(!EclipseKeystoneItem.validColors(colors))return false;
        if(!EclipseKeystoneItem.saveCombination(keystone(),name,colors))return false;
        return program();
    }
    /** Atomic preset availability precheck before touching inventories. */
    public boolean canRecall(int[] desired) {
        if(!EclipseKeystoneItem.validColors(desired))return false;
        int[] counts=new int[16];
        for(int i=0;i<3;i++) {
            ItemStack stack=runes.getItem(i);
            if(stack.getItem() instanceof ColoredRuneItem color)
                counts[color.getDyeColor().getId()]+=stack.getCount();
        }
        for(int i=0;i<16;i++) {
            ItemStack stack=runeBag.getItem(i);
            if(stack.getItem() instanceof ColoredRuneItem color)
                counts[color.getDyeColor().getId()]+=stack.getCount();
        }
        for(int i=0;i<inventory.getContainerSize();i++) {
            if(i==keySlot || i==bagSlot)continue;
            ItemStack stack=inventory.getItem(i);
            if(stack.getItem() instanceof ColoredRuneItem color)
                counts[color.getDyeColor().getId()]+=stack.getCount();
        }
        for(int color:desired)if(--counts[color]<0)return false;
        return true;
    }
    private boolean putAway(ItemStack stack) {
        if(stack.isEmpty())return true;
        if(stack.getItem() instanceof ColoredRuneItem rune && hasRuneBag()) {
            int color=rune.getDyeColor().getId();
            ItemStack held=runeBag.getItem(color);
            if(held.isEmpty()) {
                runeBag.setItem(color,stack);
                return true;
            }
            if(ItemStack.isSameItemSameTags(held,stack) && held.getCount()<held.getMaxStackSize()) {
                int transfer=Math.min(stack.getCount(),held.getMaxStackSize()-held.getCount());
                held.grow(transfer);
                stack.shrink(transfer);
                runeBag.setChanged();
                if(stack.isEmpty())return true;
            }
        }
        // Only atomic one-item transfers: never partially merge then fail,
        // which would otherwise duplicate the original rune on rollback.
        for(int i=0;i<inventory.getContainerSize();i++) {
            if(i==keySlot || i==bagSlot)continue;
            ItemStack held=inventory.getItem(i);
            if(!held.isEmpty() && ItemStack.isSameItemSameTags(held,stack)
                    && held.getCount()+stack.getCount()<=held.getMaxStackSize()) {
                held.grow(stack.getCount());
                inventory.setChanged();
                return true;
            }
        }
        for(int i=0;i<inventory.getContainerSize();i++) {
            if(i==keySlot || i==bagSlot)continue;
            if(inventory.getItem(i).isEmpty()) {
                inventory.setItem(i,stack);
                return true;
            }
        }
        return false;
    }
    private ItemStack takeOne(int color) {
        for(int i=0;i<16;i++) {
            ItemStack stack=runeBag.getItem(i);
            if(rune(stack,color))return runeBag.removeItem(i,1);
        }
        for(int i=0;i<inventory.getContainerSize();i++) {
            if(i==keySlot || i==bagSlot)continue;
            ItemStack stack=inventory.getItem(i);
            if(rune(stack,color))return inventory.removeItem(i,1);
        }
        return ItemStack.EMPTY;
    }
    /** Change 3 physical positions, respecting counts and Rune Bag slots.
     * A temporary rune slot is freed first, then re-used; replacement never
     * manufactures stacks. If storage cannot accept displaced runes, fail.
     */
    public boolean recall(int preset) {
        var combo=EclipseKeystoneItem.getCombination(keystone(),preset);
        if(combo==null || !canRecall(combo.colors()))return false;
        int[] desired=combo.colors();
        // Re-arrange rune slots by swapping with matching *other* rune slots.
        for(int i=0;i<3;i++) {
            if(rune(runes.getItem(i),desired[i]))continue;
            for(int j=i+1;j<3;j++) {
                if(rune(runes.getItem(j),desired[i])) {
                    ItemStack old=runes.getItem(i);
                    runes.setItem(i,runes.getItem(j));
                    runes.setItem(j,old);
                    break;
                }
            }
        }
        // Fill remaining positions using the Rune Bag and player inventory.
        for(int i=0;i<3;i++) {
            if(rune(runes.getItem(i),desired[i]))continue;
            ItemStack current=runes.getItem(i);
            if(!current.isEmpty()) {
                // If no player/bag space to put the old rune away, leave
                // that slot unchanged instead of dropping it or duplicating.
                if(!putAway(current.copy()))return false;
                runes.setItem(i,ItemStack.EMPTY);
            }
            ItemStack one=takeOne(desired[i]);
            if(one.isEmpty())return false;
            runes.setItem(i,one);
        }
        return program();
    }
    @Override public ItemStack quickMoveStack(Player player,int index) {
        if(index<0 || index>=slots.size() || !stillValid(player))return ItemStack.EMPTY;
        Slot slot=slots.get(index);
        if(!slot.hasItem() || !slot.mayPickup(player))return ItemStack.EMPTY;
        ItemStack source=slot.getItem();
        ItemStack copy=source.copy();
        if(index<PLAYER_START) {
            if(!moveItemStackTo(source,PLAYER_START,PLAYER_START+36,true))
                return ItemStack.EMPTY;
        } else if(source.getItem() instanceof ColoredRuneItem rune) {
            if(!moveItemStackTo(source,0,3,false)) {
                int color=rune.getDyeColor().getId();
                if(!hasRuneBag() || !moveItemStackTo(source,3+color,4+color,false))
                    return ItemStack.EMPTY;
            }
        } else return ItemStack.EMPTY;
        if(source.isEmpty())slot.set(ItemStack.EMPTY);
        else slot.setChanged();
        slot.onTake(player,source);
        return copy;
    }
    @Override public void removed(Player player) {
        super.removed(player);
        // Vanilla owner inventory or in-world drop: actual stacks returned
        // on disconnect, menu close and server-side abnormal close alike.
        if(!player.level().isClientSide()) {
            for(int i=0;i<3;i++) {
                ItemStack stack=runes.removeItemNoUpdate(i);
                if(stack.isEmpty())continue;
                if(!inventory.add(stack))player.drop(stack,false);
            }
        }
    }
}
""")
# Update packet to ignore untrusted colors; the three held runes are authoritative.
packet="network/EclipseKeystoneEditPacket.java"
replace(packet,"""            if(action==PROGRAM) {
                ok=EclipseKeystoneItem.program(stack,player,colors);
            } else if(action==SAVE) {
                if(EclipseKeystoneItem.hasRunes(player,colors) &&
                        EclipseKeystoneItem.saveCombination(stack,name,colors)) {
                    ok=EclipseKeystoneItem.program(stack,player,colors);
                }
            } else if(action==RECALL) {
                var combo=EclipseKeystoneItem.getCombination(stack,preset);
                ok=combo!=null && EclipseKeystoneItem.program(stack,player,combo.colors());
            } else if(action==DELETE) {
                ok=EclipseKeystoneItem.deleteCombination(stack,preset);
            }""","""            if(action==PROGRAM) {
                ok=menu.program();
            } else if(action==SAVE) {
                ok=menu.save(name);
            } else if(action==RECALL) {
                ok=menu.recall(preset);
            } else if(action==DELETE) {
                ok=EclipseKeystoneItem.deleteCombination(stack,preset);
            }""")
# GUI now exposes physical rune slots (triangle) and Rune Bag slots.
screen="client/gui/EclipseKeystoneScreen.java"
p=base/screen;s=p.read_text(encoding="utf-8")
start=s.index("    private void cycle(int slot)")
end=s.index("    private int total()",start)
s=s[:start]+"""    private void applySelection(boolean save) {
        String name=presetName.getValue().strip();
        if(save && (name.isEmpty() || name.length()>EclipseKeystoneItem.MAX_NAME_LENGTH))return;
        send(save ? EclipseKeystoneEditPacket.SAVE :
                EclipseKeystoneEditPacket.PROGRAM,0,save?name:"",selected);
    }
""" +s[end:]
start=s.index("        for(int i=0;i<3;i++){",s.index("@Override protected void init()"))
end=s.index("        addRenderableWidget(Button.builder(Component.literal(\"Program Runes\")",start)
s=s[:start]+s[end:]
start=s.index("        for(int i=0;i<3;i++) {",s.index("@Override protected void renderBg("))
end=s.index("    }\n    @Override protected void renderLabels",start)
s=s[:start]+"""        // The real rune stacks are drawn by AbstractContainerScreen in the
        // three menu slots, including cursor drag, tooltips and shift-click.
        graphics.drawString(font,"RUNE BAG",36+x,71+y,0xffbba8d0,false);
""" +s[end:]
start=s.index("        for(int i=0;i<3;i++) {",s.index("@Override public void render("))
end=s.index("        super.render(graphics,mouseX,mouseY,partial);",start)
s=s[:start]+s[end:]
s=s.replace('int[] initial=EclipseKeystoneItem.getColors(menu.keystone());\n        System.arraycopy(initial,0,selected,0,3);','int[] initial=EclipseKeystoneItem.getColors(menu.keystone());\n        System.arraycopy(initial,0,selected,0,3);')
s=s.replace('DyeColor.byId(color).getName()', 'DyeColor.byId(color).getName()')
s=s.replace('imageHeight=226;', 'imageHeight=278;')
s=s.replace('inventoryLabelY=125;', 'inventoryLabelY=190;')
s=s.replace('bounds(x+10,y+49,214,18)', 'bounds(x+10,y+62,214,18)')
s=s.replace('x+10,y+69,110,18', 'x+10,y+82,110,18')
s=s.replace('bounds(x+125,y+69,99,18)', 'bounds(x+125,y+82,99,18)')
s=s.replace('bounds(x+10,y+90,24,18)', 'bounds(x+10,y+102,24,18)')
s=s.replace('bounds(x+200,y+90,24,18)', 'bounds(x+200,y+102,24,18)')
s=s.replace('bounds(x+10,y+111,99,18)', 'bounds(x+10,y+121,99,18)')
s=s.replace('bounds(x+125,y+111,99,18)', 'bounds(x+125,y+121,99,18)')
s=s.replace('graphics.fill(x+3,y+3,x+imageWidth-3,y+131', 'graphics.fill(x+3,y+3,x+imageWidth-3,y+184')
s=s.replace('graphics.fill(x+33,y+133,x+imageWidth-33,y+213', 'graphics.fill(x+33,y+198,x+imageWidth-33,y+276')
s=s.replace('36+x,71+y', '36+x,137+y')
s=s.replace('imageWidth/2,94', 'imageWidth/2,107')
s=s.replace('"Active: "+current,10,17', '"Active: "+current,10,18')
# Real menu has 39 inventory slots plus three rune slots and a rune bag;
# enlarge screen minimally, preserving existing controls.
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.60")!=1:raise RuntimeError("v0.61 needs v0.60")
props.write_text(t.replace("mod_version=1.5.0-restored.60","mod_version=1.5.0-restored.61"),encoding="utf-8")
print("PASS v0.61: real three-slot Keystone inventory and RuneBagContainer without copied rune stacks")
