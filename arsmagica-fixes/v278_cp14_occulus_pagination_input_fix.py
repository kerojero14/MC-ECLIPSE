#!/usr/bin/env python3
"""CP14 v2.78 – make Oculus pagination, sparse skill-tab index mapping,
and mouse/drag UI actually behave on a 1.20.1 Forge client.

Old upstream Oculus:
 - 16 tabs/page draw ALL tabs at index%8 y=-22 (positions overlap).
 - onPageChanged() wasn't called on initial load; hidden pages overlap.
 - maxPage derived from number of tabs rather than max registered index.
 - setActiveTab(index) treats tab.index() as list array index, crashing
   when registry order/IDs differ or modded tabs are sparse.
 - when setActiveTab reinitialized Screen, page changed but new page
   retained incorrect prev button state.
 - mouse drag coords were not transformed to local Oculus screen space.

No new tab registrations, server skill purchases, packets or skill points.
All fixes remain client-only; pure pagination maths are independently
testable without loading net.minecraft.client on a dedicated server.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v278_cp14_occulus_pagination_input_fix.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
file=src/"client/gui/occulus/OcculusScreen.java"
s=file.read_text(encoding="utf-8")
def swap(a,b):
 global s
 if s.count(a)!=1:raise RuntimeError("CP14 Oculus source drift: "+repr(a[:120]))
 s=s.replace(a,b,1)

utility=src/"common/util/EclipseCP14OculusLayout.java"
utility.parent.mkdir(parents=True,exist_ok=True)
if utility.exists():raise RuntimeError("CP14 Oculus layout duplicate")
utility.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.util;

/** Server-safe pure layout rules for the 1.20.1 Oculus GUI.
 * Tabs 0..15 belong to first page. Tabs 8..15 are visibly
 * separated in a second row ABOVE the main 210x210 panel.
 */
public final class EclipseCP14OculusLayout {
    public static final int TABS_PER_PAGE=16;
    public static final int TABS_PER_ROW=8;
    public static final int TAB_SIZE=22;
    public static final int TAB_GAP=2;
    private EclipseCP14OculusLayout(){}
    public static int pageForIndex(int index){
        return Math.max(0,index)/TABS_PER_PAGE;
    }
    public static int columnForIndex(int index){
        return Math.floorMod(index,TABS_PER_ROW);
    }
    public static int rowForIndex(int index){
        return Math.floorMod(index,TABS_PER_PAGE)/TABS_PER_ROW;
    }
    public static int xForIndex(int index){
        return 7+columnForIndex(index)*(TAB_SIZE+TAB_GAP);
    }
    public static int yForIndex(int index){
        return -TAB_SIZE-rowForIndex(index)*(TAB_SIZE+TAB_GAP);
    }
    public static int clampPage(int selected,int maxPage){
        return Math.max(0,Math.min(Math.max(0,maxPage),selected));
    }
}
""",encoding="utf-8")

swap('''            OcculusTabButton button = new OcculusTabButton(tabIndex, 7 + tabIndex % 8 * (tabSize + 2), -tabSize, posX, posY, tab, e -> setActiveTab(tabIndex)); // (b, p, x, y) -> renderTooltip(p, tab.getDisplayName(minecraft.level.registryAccess()), x, y)''',
 '''            OcculusTabButton button = new OcculusTabButton(
                tabIndex,
                com.github.minecraftschurlimods.arsmagicalegacy.common.util
                    .EclipseCP14OculusLayout.xForIndex(tabIndex),
                com.github.minecraftschurlimods.arsmagicalegacy.common.util
                    .EclipseCP14OculusLayout.yForIndex(tabIndex),
                posX, posY, tab, e -> setActiveTab(tabIndex));''')
swap('''        int tabSize = 22;
''','')
swap('''        maxPage = (int) Math.floor((float) (registry.size() - 1) / 16F);''',
 '''        // The immutable tab.index() values need not be contiguous
        // and Forge datapacks may register tabs in a different order.
        int highest=registry.stream().mapToInt(OcculusTab::index)
            .max().orElse(0);
        maxPage=com.github.minecraftschurlimods.arsmagicalegacy.common.util
            .EclipseCP14OculusLayout.pageForIndex(highest);
        page=com.github.minecraftschurlimods.arsmagicalegacy.common.util
            .EclipseCP14OculusLayout.clampPage(
                com.github.minecraftschurlimods.arsmagicalegacy.common.util
                    .EclipseCP14OculusLayout.pageForIndex(activeTabIndex),
                maxPage);''')
swap('''        nextPage.active = page < maxPage;
        prevPage.active = false;''',
 '''        nextPage.active = page < maxPage;
        prevPage.active = page > 0;''')
swap('''        if (activeTab == null) {
            setActiveTab(activeTabIndex);
        }
        addRenderableWidget(activeTab).init(TAB_WIDTH, TAB_HEIGHT, width, height, posX + 7, posY + 7);''',
 '''        if (activeTab == null) {
            // setActiveTab() calls init(), which already creates widgets.
            // Stop the outer init to prevent duplicate tab widgets.
            setActiveTab(activeTabIndex);
            return;
        }
        addRenderableWidget(activeTab).init(TAB_WIDTH, TAB_HEIGHT, width, height, posX + 7, posY + 7);''')

swap('''        addRenderableWidget(activeTab).init(TAB_WIDTH, TAB_HEIGHT, width, height, posX + 7, posY + 7);''',
 '''        addRenderableWidget(activeTab).init(TAB_WIDTH, TAB_HEIGHT, width, height, posX + 7, posY + 7);
        // Must happen AFTER all tab buttons have been registered.
        onPageChanged();''')
swap('''        graphics.blit(OVERLAY, 7 + activeTabIndex % 8 * 24, -15, 0, 0, GUI_HEIGHT, 22, 22, 256, 256);''',
 '''        // The active-tab marker uses the same page/row coordinates
        // as the clickable tab, including tabs 8..15.
        int markerX=com.github.minecraftschurlimods.arsmagicalegacy.common.util
            .EclipseCP14OculusLayout.xForIndex(activeTabIndex);
        int markerY=com.github.minecraftschurlimods.arsmagicalegacy.common.util
            .EclipseCP14OculusLayout.yForIndex(activeTabIndex)+7;
        graphics.blit(OVERLAY, markerX, markerY, 0, 0,
                      GUI_HEIGHT, 22, 22, 256, 256);''')
swap('''        page -= 1;''',
 '''        if(page<=0)return;
        page -= 1;''')
swap('''        page += 1;''',
 '''        if(page>=maxPage)return;
        page += 1;''')
swap('''                b.visible = (int) Math.floor((float) b.getIndex() / 16F) == page;''',
 '''                b.visible =
                    com.github.minecraftschurlimods.arsmagicalegacy.common.util
                        .EclipseCP14OculusLayout.pageForIndex(b.getIndex())==page;''')
swap('''            OcculusTab tab = occulusTabRegistry.stream().sorted(Comparator.comparing(OcculusTab::index)).toArray(OcculusTab[]::new)[tabIndex];
            activeTab = tab.rendererFactory().get().create(tab, this);
            init();''',
 '''            // tab.index() is a stable public ID, NOT the ordinal
            // position inside the registry's sorted array.
            OcculusTab tab=occulusTabRegistry.stream()
                .filter(t -> t.index()==tabIndex)
                .findFirst().orElse(null);
            if(tab==null){
                tab=occulusTabRegistry.stream()
                    .min(Comparator.comparingInt(OcculusTab::index))
                    .orElse(null);
                if(tab==null)return;
            }
            activeTabIndex=tab.index();
            activeTab=tab.rendererFactory().get().create(tab,this);
            init();''')
swap('''    @Override
    public boolean mouseReleased(double pMouseX, double pMouseY, int pButton) {''',
 '''    @Override
    public boolean mouseDragged(double pMouseX,double pMouseY,int pButton,
                                double dragX,double dragY){
        return super.mouseDragged(pMouseX-posX,pMouseY-posY,
                                  pButton,dragX,dragY);
    }

    @Override
    public boolean mouseReleased(double pMouseX, double pMouseY, int pButton) {''')
swap('''    @Override
    public boolean mouseReleased(double pMouseX, double pMouseY, int pButton) {''',
 '''    @Override
    public boolean mouseScrolled(double pMouseX,double pMouseY,double delta){
        return super.mouseScrolled(pMouseX-posX,pMouseY-posY,delta);
    }

    @Override
    public boolean mouseReleased(double pMouseX, double pMouseY, int pButton) {''')

file.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.277")!=1:
 raise RuntimeError("CP14 v2.78 must follow v2.77")
props.write_text(v.replace("mod_version=1.5.0-restored.277",
                           "mod_version=1.5.0-restored.278"),encoding="utf-8")
print("CP14 v2.78 real Oculus 16 tabs/page in 2 rows, sparse tab IDs, initial visibility, drag-coordinates; source only")
