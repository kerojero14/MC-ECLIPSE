#!/usr/bin/env python3
"""CP14 v2.81: selected Oculus tab highlight follows actual
registered ordinal and page, including the BOTTOM row.

Previous 1.20.1 OcculusScreen drew the selected tab highlight
using activeTabIndex%8 at Y=-15 even for tab indices 8-15 or
later pages. v279 resolves tab-ID/page geometry; this aligns
highlight sprite with the same actual tab position and hides
it when another page is displayed, without altering skill
unlock, registry IDs or keyboard navigation.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v281_cp14_occulus_active_tab_highlight.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/client/gui/occulus/OcculusScreen.java"
s=p.read_text(encoding="utf-8")
def sub(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("CP14 v2.81 Oculus highlight anchor drift: "+old[:100])
 s=s.replace(old,new,1)
sub('''    private final Map<Integer,Integer> cp14TabPage = new HashMap<>();''',
 '''    private final Map<Integer,Integer> cp14TabPage = new HashMap<>();
    private final Map<Integer,Integer> cp14TabOrdinal = new HashMap<>();''')
sub('''        cp14TabPage.clear();
        maxPage = Math.max(0,(ordered.size()-1)/16);''',
 '''        cp14TabPage.clear();
        cp14TabOrdinal.clear();
        maxPage = Math.max(0,(ordered.size()-1)/16);''')
sub('''            cp14TabPage.put(tabIndex,ordinal/16);''',
 '''            cp14TabPage.put(tabIndex,ordinal/16);
            cp14TabOrdinal.put(tabIndex,ordinal);''')
sub('''        graphics.blit(OVERLAY, 7 + activeTabIndex % 8 * 24, -15, 0, 0, GUI_HEIGHT, 22, 22, 256, 256);''',
 '''        // Highlight only the selected registered tab on the visible
        // page. Do not assume tab.index() equals ordinal position.
        int selectedOrdinal=cp14TabOrdinal.getOrDefault(activeTabIndex,-1);
        if(selectedOrdinal>=0 && selectedOrdinal/16==page){
            int rowSlot=selectedOrdinal%16;
            int highlightX=7+(rowSlot%8)*24;
            int highlightY=rowSlot<8?-15:GUI_HEIGHT+7;
            graphics.blit(OVERLAY,highlightX,highlightY,
                          0,0,GUI_HEIGHT,22,22,256,256);
        }''')
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.280")!=1:
 raise RuntimeError("CP14 v2.81 follows v2.80")
props.write_text(v.replace("mod_version=1.5.0-restored.280",
                           "mod_version=1.5.0-restored.281"),encoding="utf-8")
print("CP14 v2.81: Oculus highlight tracks selected ordinal/page including bottom row; source only")
