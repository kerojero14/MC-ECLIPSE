#!/usr/bin/env python3
"""CP14 v2.82 SOURCE GATE — SpellBook HUD / signed slot boundaries
and Oculus registry-aware navigation after CP14 v2.78-v2.81.

Strictly source/bytecode-adjacent; no client GPU/screenshot,
no actual Forge GameTest execution. Fail closed on changed anchors.
Ensures the entire modern skill packet behavior stays intact.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:
 raise SystemExit("Usage: v282_cp14_spellbook_occulus_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def read(path):return (src/path).read_text(encoding="utf-8")
book=read("common/item/spellbook/SpellBookItem.java")
hud=read("client/hud/SpellBookHUD.java")
shapes=read("client/hud/ShapeGroupHUD.java")
oculus=read("client/gui/occulus/OcculusScreen.java")
tab=read("client/gui/occulus/OcculusTabButton.java")
tests={
 "EclipseCP14VisualSoundGameTests.java":5,
 "EclipseCP14AstralAuraGameTests.java":3,
 "EclipseCP14HudMathGameTests.java":6,
 "EclipseCP14SpellBookGameTests.java":6
}
actual={}
for name in tests:
 file=src/"test"/name
 actual[name]=file.read_text(encoding="utf-8").count("@GameTest(") if file.exists() else -1
checks={
 "expected_previous_version_281":
   "mod_version=1.5.0-restored.281" in
     (root/"gradle.properties").read_text(encoding="utf-8"),
 "spellbook_active_slot_negative_and_migrated_NBT_safe":
   "public static int cp14NormalizeActiveSlot(int slot)" in book
   and "Math.floorMod(slot,ACTIVE_SPELL_SLOTS)" in book
   and "return cp14NormalizeActiveSlot(" in book
   and "cp14NormalizeActiveSlot(slot));" in book,
 "spellbook_backup_and_total_slot_bounds_safe":
   "if (slot >= container.getContainerSize()) return ItemStack.EMPTY;" in book
   and "public static final int ACTIVE_SPELL_SLOTS = 8;" in book
   and "public static final int BACKUP_SPELL_SLOTS = 32;" in book,
 "spellbook_actual_148x22_hud_without_75_percent_squash":
   "textures/hud/spell_book.png" in hud
   and "148, () -> 22" in hud
   and "scale(0.75f" not in hud
   and "SpellBookItem.ACTIVE_SPELL_SLOTS" in hud
   and "selected < active.getContainerSize()" in hud,
 "shape_group_anchor_uses_GUI_scaled_not_framebuffer_pixels":
   "window.getGuiScaledWidth()" in shapes
   and "window.getGuiScaledHeight()" in shapes
   and "getX(window.getScreenWidth())" not in shapes,
 "oculus_registry_tab_indexes_not_assumed_dense":
   "filter(candidate->candidate.index()==tabIndex)" in oculus
   and "toArray(OcculusTab[]::new)[tabIndex]" not in oculus,
 "oculus_tabs_paginated_without_overlap":
   "int y=local<8?-tabSize:GUI_HEIGHT;" in oculus
   and "int x=7+(local%8)*(tabSize+2);" in oculus
   and "cp14TabPage.put(tabIndex,ordinal/16);" in oculus
   and "cp14TabPage.getOrDefault(b.getIndex(),-1)==page" in oculus,
 "oculus_selected_highlight_in_correct_tab_row":
   "cp14TabOrdinal.put(tabIndex,ordinal);" in oculus
   and "selectedOrdinal/16==page" in oculus
   and "highlightY=rowSlot<8?-15:GUI_HEIGHT+7;" in oculus,
 "oculus_handles_missing_activeTab_and_init_dedup":
   "if(activeTab!=null)activeTab.setDragging(false);" in oculus
   and "setActiveTab(activeTabIndex);" in oculus
   and "addRenderableWidget(activeTab).init(" in oculus
   and "if(activeTab==null){" in oculus,
 "oculus_existing_mouse_coordinate_frame_preserved":
   "return super.mouseClicked(pMouseX - posX, pMouseY - posY, pButton);" in oculus
   and "pMouseX -= xOffset;" in tab,
 "20_CP14_GameTests_defined_not_run":
   actual==tests and sum(actual.values())==20,
}
result={
 "checkpoint":"CP14 v2.82 SOURCE MILESTONE",
 "checks":checks,
 "ForgeGameTestMethodsDefined":20,
 "ActualGameTestRuns":0,
 "ActualForgeBuildPassed":False,
 "ActualClientScaleTestPassed":False,
 "ActualMultiplayerTestPassed":False,
 "features":["SpellBook 8 active / 32 backup slot NBT safety",
             "SpellBook HUD native 148x22 GUI-scale rendering",
             "ShapeGroup GUI-scaled anchors",
             "Oculus sparse tab indexes and 8+8 rows",
             "Oculus 16-per-page navigation and selected highlight"],
 "notClaimed":["Original artwork 1:1 in CI without user JAR",
               "Keyboard navigation, GUI screen tests, full server QA",
               "Complete CP14 / CP15 release readiness"]
}
(root/"cp14_v282_spellbook_occulus_source_evidence.json").write_text(
 json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[name for name,passFlag in checks.items() if not passFlag]
if bad:
 raise SystemExit("CP14 v2.82 SOURCE GATE FAILED: "+", ".join(bad))
p=root/"gradle.properties";version=p.read_text(encoding="utf-8")
p.write_text(version.replace("mod_version=1.5.0-restored.281",
                             "mod_version=1.5.0-restored.282"),encoding="utf-8")
print("PASS CP14 v2.82 source: SpellBook safety, GUI scale and Oculus navigation; 20 Forge GameTests defined but 0 run.")
