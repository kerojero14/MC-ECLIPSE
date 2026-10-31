#!/usr/bin/env python3
"""CP8 v1.54 – make real new Focus, Staff, and earlier Bound equipment visible
in vanilla Creative categories without creating a duplicate Creative Tab.
No runtime or GitHub Actions tests performed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v154_cp8_creative_visibility.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/EclipseOriginalCreativeVisibility.java"
s=file.read_text(encoding="utf-8")
def once(old,new):
    global s
    if s.count(old)!=1:raise RuntimeError("CP8 v1.54 source drift "+repr(old))
    s=s.replace(old,new,1)
once("            event.accept(AMItems.MONSTER_FOCUS);",
     "            event.accept(AMItems.MONSTER_FOCUS);\n            event.accept(AMItems.CHARGE_FOCUS);")
anchor="        if(event.getTabKey().equals(CreativeModeTabs.FUNCTIONAL_BLOCKS)){"
once(anchor,
"""        if(event.getTabKey().equals(CreativeModeTabs.COMBAT)){
            event.accept(AMItems.SPELL_STAFF_LESSER);
            event.accept(AMItems.SPELL_STAFF_STANDARD);
            event.accept(AMItems.SPELL_STAFF_GREATER);
            event.accept(AMItems.BOUND_SWORD);
            event.accept(AMItems.BOUND_BOW);
            event.accept(AMItems.BOUND_SHIELD);
        }
        if(event.getTabKey().equals(CreativeModeTabs.TOOLS_AND_UTILITIES)){
            event.accept(AMItems.BOUND_PICKAXE);
            event.accept(AMItems.BOUND_AXE);
            event.accept(AMItems.BOUND_SHOVEL);
            event.accept(AMItems.BOUND_HOE);
        }
"""+anchor)
file.write_text(s,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.153")!=1:
    raise RuntimeError("CP8 v1.54 must follow v1.53")
props.write_text(s.replace("mod_version=1.5.0-restored.153",
                           "mod_version=1.5.0-restored.154"),encoding="utf-8")
print("CP8 v1.54 Focus/Staff/Bound equipment in Creative tabs SOURCE ONLY.")
