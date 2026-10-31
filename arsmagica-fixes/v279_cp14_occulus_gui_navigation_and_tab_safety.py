#!/usr/bin/env python3
"""CP14 v2.79: repair Oculus tab pagination, sparse registered indexes,
duplicate active tab widget creation, and last-page selection.

The upstream 1.20.1 OcculusScreen assumed registered tab.index() was
a dense zero-based array index and always placed all 16/page buttons
into the same first-row eight positions. This breaks with added
tab registrations and custom modpacks (inaccessible overlapping tabs
and ArrayIndexOutOfBounds on an index gap).

Sort registered tabs by real index, lay eight across TOP and eight
across BOTTOM, page using ordinal (rather than sparse ID) and find
active tabs by registry index, not list offset. Reset/reopen widgets
without adding activeTab twice and clamp paging. Clicking remains
client-local and the existing server-signed LearnSkillPacket and
skill prerequisite checks are NOT modified.

No new config, network messages, skills, GUI textures, menu or blocks.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v279_cp14_occulus_gui_navigation_and_tab_safety.py upstream")
root=Path(sys.argv[1])
path=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/client/gui/occulus/OcculusScreen.java"
s=path.read_text(encoding="utf-8")
def edit(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("CP14 v2.79 Oculus source anchor drift: "+repr(old[:100]))
 s=s.replace(old,new,1)
edit("import java.util.List;","import java.util.List;\nimport java.util.Map;\nimport java.util.HashMap;")
edit("    private final List<OcculusTabButton> buttons = new ArrayList<>();",
 """    private final List<OcculusTabButton> buttons = new ArrayList<>();
    /** Original tab.index() is a registry ID, NOT a dense page slot.
     * Map IDs to ordinal pages; supports third-party Oculus tabs.
     */
    private final Map<Integer,Integer> cp14TabPage = new HashMap<>();""")
edit('''        int tabSize = 22;
        for (OcculusTab tab : registry) {
            int tabIndex = tab.index();
            OcculusTabButton button = new OcculusTabButton(tabIndex, 7 + tabIndex % 8 * (tabSize + 2), -tabSize, posX, posY, tab, e -> setActiveTab(tabIndex)); // (b, p, x, y) -> renderTooltip(p, tab.getDisplayName(minecraft.level.registryAccess()), x, y)
            addRenderableWidget(button);
            buttons.add(button);
        }
        maxPage = (int) Math.floor((float) (registry.size() - 1) / 16F);''',
 '''        int tabSize = 22;
        List<OcculusTab> ordered = registry.stream()
            .sorted(Comparator.comparingInt(OcculusTab::index)).toList();
        cp14TabPage.clear();
        maxPage = Math.max(0,(ordered.size()-1)/16);
        page = Math.max(0,Math.min(page,maxPage));
        for(int ordinal=0;ordinal<ordered.size();ordinal++){
            OcculusTab tab=ordered.get(ordinal);
            int tabIndex=tab.index();
            int local=ordinal%16;
            cp14TabPage.put(tabIndex,ordinal/16);
            // Top row 0..7, bottom row 8..15. Existing code put all
            // 16 buttons on the same first eight positions.
            int x=7+(local%8)*(tabSize+2);
            int y=local<8?-tabSize:GUI_HEIGHT;
            OcculusTabButton button=new OcculusTabButton(
                tabIndex,x,y,posX,posY,tab,e->setActiveTab(tabIndex));
            button.visible=ordinal/16==page;
            addRenderableWidget(button);
            buttons.add(button);
        }''')
edit('''        nextPage.active = page < maxPage;
        prevPage.active = false;''',
 '''        nextPage.active = page < maxPage;
        prevPage.active = page > 0;''')
edit('''        if (activeTab == null) {
            setActiveTab(activeTabIndex);
        }
        addRenderableWidget(activeTab).init(TAB_WIDTH, TAB_HEIGHT, width, height, posX + 7, posY + 7);''',
 '''        if(activeTab==null){
            // setActiveTab() calls init() itself. Do NOT add the same
            // OcculusTabRenderer a second time in the outer init().
            setActiveTab(activeTabIndex);
            return;
        }
        addRenderableWidget(activeTab).init(TAB_WIDTH, TAB_HEIGHT,
            width,height,posX+7,posY+7);''')
edit('''        page -= 1;''','''        page = Math.max(0,page-1);''')
edit('''        page += 1;''','''        page = Math.min(maxPage,page+1);''')
edit('''                b.visible = (int) Math.floor((float) b.getIndex() / 16F) == page;''',
 '''                b.visible = cp14TabPage.getOrDefault(b.getIndex(),-1)==page;''')
edit('''        activeTabIndex = tabIndex;
        if (minecraft != null) {
            clearWidgets();
            buttons.clear();
            Registry<OcculusTab> occulusTabRegistry = minecraft.level.registryAccess().registryOrThrow(OcculusTab.REGISTRY_KEY);
            OcculusTab tab = occulusTabRegistry.stream().sorted(Comparator.comparing(OcculusTab::index)).toArray(OcculusTab[]::new)[tabIndex];
            activeTab = tab.rendererFactory().get().create(tab, this);
            init();
        }''',
 '''        if(minecraft==null||minecraft.level==null){
            activeTabIndex=tabIndex;
            return;
        }
        Registry<OcculusTab> registry=minecraft.level.registryAccess()
            .registryOrThrow(OcculusTab.REGISTRY_KEY);
        // Some registries contain sparse or nonsequential indices.
        // Never index a sorted array with tab.index().
        OcculusTab tab=registry.stream()
            .filter(candidate->candidate.index()==tabIndex)
            .findFirst().orElse(null);
        if(tab==null){
            tab=registry.stream()
                .min(Comparator.comparingInt(OcculusTab::index))
                .orElse(null);
        }
        if(tab==null)return;
        activeTabIndex=tab.index();
        clearWidgets();
        buttons.clear();
        activeTab=tab.rendererFactory().get().create(tab,this);
        init();''')
edit('''        activeTab.setDragging(false);''',
 '''        if(activeTab!=null)activeTab.setDragging(false);''')
# Re-select the page that actually contains the newly opened tab.
edit('''        activeTabIndex=tab.index();
        clearWidgets();''',
 '''        activeTabIndex=tab.index();
        page=cp14TabPage.getOrDefault(activeTabIndex,Math.max(0,page));
        clearWidgets();''')
path.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.278")!=1:
 raise RuntimeError("CP14 v2.79 follows v2.78")
props.write_text(v.replace("mod_version=1.5.0-restored.278",
                           "mod_version=1.5.0-restored.279"),encoding="utf-8")
print("CP14 v2.79 Oculus: safe sparse-index tab lookup, 8 top + 8 bottom, bounded paging, no duplicate active tab widget; SOURCE ONLY")
