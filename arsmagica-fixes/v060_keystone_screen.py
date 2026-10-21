#!/usr/bin/env python3
"""v0.60 client Keystone screen: visible three rune selectors + named preset controls."""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v060_keystone_screen.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=base/"client/gui/EclipseKeystoneScreen.java"
if p.exists():raise RuntimeError("Keystone screen already exists")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.client.gui;

import com.github.minecraftschurlimods.arsmagicalegacy.ArsMagicaLegacy;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.ColoredRuneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.menu.EclipseKeystoneMenu;
import com.github.minecraftschurlimods.arsmagicalegacy.network.EclipseKeystoneEditPacket;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.DyeColor;
import java.util.Arrays;

/** AM2 GuiKeystone restored as a server-authoritative editor. The three
 * clickable rune positions are visual selectors, not items created in
 * a fake inventory. Every operation rechecks real rune stacks server-side.
 */
public final class EclipseKeystoneScreen extends AbstractContainerScreen<EclipseKeystoneMenu> {
    private final int[] selected={-1,-1,-1};
    private Button[] runeButtons=new Button[3];
    private EditBox presetName;
    private int selectedPreset;

    public EclipseKeystoneScreen(EclipseKeystoneMenu menu,Inventory inventory,Component title) {
        super(menu,inventory,title);
        imageWidth=236;
        imageHeight=226;
        inventoryLabelX=36;
        inventoryLabelY=125;
        titleLabelX=10;
        titleLabelY=8;
        int[] initial=EclipseKeystoneItem.getColors(menu.keystone());
        System.arraycopy(initial,0,selected,0,3);
    }
    private void send(int action,int preset,String name,int[] colors) {
        ArsMagicaLegacy.NETWORK_HANDLER.sendToServer(
                new EclipseKeystoneEditPacket(action,colors.clone(),preset,name));
    }
    private void cycle(int slot) {
        // Only runes really carried in the player inventory are selectable.
        Inventory inv=menu.keystone().isEmpty() ? null : minecraft.player.getInventory();
        if(inv==null)return;
        for(int offset=1;offset<=16;offset++) {
            int test=Math.floorMod(selected[slot]+offset,16);
            int available=0,usedElsewhere=0;
            for(int i=0;i<inv.getContainerSize();i++)
                if(inv.getItem(i).getItem() instanceof ColoredRuneItem rune
                        && rune.getDyeColor().getId()==test)
                    available+=inv.getItem(i).getCount();
            for(int i=0;i<3;i++)
                if(i!=slot && selected[i]==test)usedElsewhere++;
            if(available>usedElsewhere) {
                selected[slot]=test;
                return;
            }
        }
    }
    private boolean validSelection(){return EclipseKeystoneItem.validColors(selected);}
    private void applySelection(boolean save) {
        if(!validSelection())return;
        String name=presetName.getValue().strip();
        if(save && (name.isEmpty() || name.length()>EclipseKeystoneItem.MAX_NAME_LENGTH))return;
        send(save ? EclipseKeystoneEditPacket.SAVE :
                EclipseKeystoneEditPacket.PROGRAM,0,save?name:"",selected);
    }
    private int total(){return EclipseKeystoneItem.numCombinations(menu.keystone());}
    private void movePreset(int direction) {
        if(total()==0)return;
        selectedPreset=Math.floorMod(selectedPreset+direction,total());
        showPreset();
    }
    private void showPreset() {
        var combo=EclipseKeystoneItem.getCombination(menu.keystone(),selectedPreset);
        if(combo==null)return;
        presetName.setValue(combo.name());
        System.arraycopy(combo.colors(),0,selected,0,3);
    }
    private void recall() {
        if(total()==0)return;
        send(EclipseKeystoneEditPacket.RECALL,selectedPreset,"",selected);
        showPreset();
    }
    private void forget() {
        if(total()==0)return;
        send(EclipseKeystoneEditPacket.DELETE,selectedPreset,"",selected);
        if(selectedPreset>=total()-1)selectedPreset=Math.max(0,total()-2);
    }
    @Override protected void init() {
        super.init();
        int x=leftPos,y=topPos;
        for(int i=0;i<3;i++){
            final int slot=i;
            runeButtons[i]=addRenderableWidget(Button.builder(Component.literal("?"),
                    btn->cycle(slot)).bounds(x+10+i*73,y+27,68,19).build());
        }
        addRenderableWidget(Button.builder(Component.literal("Program Runes"),
                btn->applySelection(false)).bounds(x+10,y+49,214,18).build());
        presetName=addRenderableWidget(new EditBox(font,x+10,y+69,110,18,
                Component.literal("Combination name")));
        presetName.setMaxLength(EclipseKeystoneItem.MAX_NAME_LENGTH);
        addRenderableWidget(Button.builder(Component.literal("Save"),
                btn->applySelection(true)).bounds(x+125,y+69,99,18).build());
        addRenderableWidget(Button.builder(Component.literal("<"),
                btn->movePreset(-1)).bounds(x+10,y+90,24,18).build());
        addRenderableWidget(Button.builder(Component.literal(">"),
                btn->movePreset(1)).bounds(x+200,y+90,24,18).build());
        addRenderableWidget(Button.builder(Component.literal("Recall"),
                btn->recall()).bounds(x+10,y+111,99,18).build());
        addRenderableWidget(Button.builder(Component.literal("Forget"),
                btn->forget()).bounds(x+125,y+111,99,18).build());
    }
    @Override protected void renderBg(GuiGraphics graphics,float partial,int mouseX,int mouseY) {
        int x=leftPos,y=topPos;
        graphics.fill(x,y,x+imageWidth,y+imageHeight,0xff1a1724);
        graphics.fill(x+3,y+3,x+imageWidth-3,y+131,0xff2b2438);
        graphics.fill(x+33,y+133,x+imageWidth-33,y+213,0xff363342);
        for(int i=0;i<3;i++) {
            int color=selected[i];
            if(color>=0 && color<=15) {
                int rgb=DyeColor.byId(color).getTextColor()|0xff000000;
                graphics.fill(x+15+i*73,y+30,x+20+i*73,y+43,rgb);
            }
        }
    }
    @Override protected void renderLabels(GuiGraphics graphics,int mouseX,int mouseY) {
        graphics.drawString(font,"Keystone Rune Editor",10,8,0xffe3d8ff,false);
        int count=total();
        if(count>0 && selectedPreset>=count)selectedPreset=count-1;
        var combo=count>0?EclipseKeystoneItem.getCombination(menu.keystone(),selectedPreset):null;
        String label=combo==null?"No saved combinations":
                (selectedPreset+1)+"/"+count+"  "+combo.name();
        graphics.drawCenteredString(font,label,imageWidth/2,94,0xffe8dabb);
        int[] stored=EclipseKeystoneItem.getColors(menu.keystone());
        String current=EclipseKeystoneItem.validColors(stored)?
                Arrays.toString(stored):"Not programmed";
        graphics.drawString(font,"Active: "+current,10,115,0xffbab1d6,false);
    }
    @Override public void render(GuiGraphics graphics,int mouseX,int mouseY,float partial) {
        renderBackground(graphics);
        for(int i=0;i<3;i++) {
            int color=selected[i];
            runeButtons[i].setMessage(Component.literal(color<0?"Empty":
                    DyeColor.byId(color).getName().getString()));
        }
        super.render(graphics,mouseX,mouseY,partial);
        renderTooltip(graphics,mouseX,mouseY);
    }
}
""",encoding="utf-8")
client=base/"client/ClientInit.java"
text=client.read_text(encoding="utf-8")
anchor="        MenuScreens.register(AMMenuTypes.SPELL_BOOK.get(), SpellBookScreen::new);"
if text.count(anchor)!=1:raise RuntimeError("v0.60 ClientInit screen anchor missing")
text=text.replace(anchor,anchor+"""
        MenuScreens.register(AMMenuTypes.KEYSTONE_EDITOR.get(),
                com.github.minecraftschurlimods.arsmagicalegacy.client.gui.EclipseKeystoneScreen::new);""",1)
client.write_text(text,encoding="utf-8")
print("PASS v0.60 real Rune Editor Screen with three rune selectors, save/recall/forget buttons and server packet sender")
