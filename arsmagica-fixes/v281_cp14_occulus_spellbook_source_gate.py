#!/usr/bin/env python3
"""CP14 v2.81: strict STATIC Oculus and SpellBook source regression gate.

Every previously existing menu/renderer remains in the original
classpath; this script checks real source/UI wiring and server-only
6 new GameTests for Oculus math and SpellBook boundary safety.
It deliberately does not instantiate Minecraft client classes
on dedicated server, and it does not claim GUI clicks / Java17
Forge builds passed.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v281_cp14_occulus_spellbook_source_gate.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def text(path):return (src/path).read_text(encoding="utf-8")
occulus=text("client/gui/occulus/OcculusScreen.java")
layout=text("common/util/EclipseCP14OculusLayout.java")
book=text("common/item/spellbook/SpellBookItem.java")
bookHud=text("client/hud/SpellBookHUD.java")
shape=text("client/hud/ShapeGroupHUD.java")
gameTests={
 "EclipseCP14VisualSoundGameTests.java":5,
 "EclipseCP14AstralAuraGameTests.java":3,
 "EclipseCP14HudMathGameTests.java":6,
 "EclipseCP14OculusSpellBookGameTests.java":6
}
counts={}
for filename in gameTests:
 path=src/"test"/filename
 counts[filename]=path.read_text(encoding="utf-8").count("@GameTest(") if path.is_file() else -1
checks={
 "version_280_before_final_gate":
    "mod_version=1.5.0-restored.280" in
    (root/"gradle.properties").read_text(encoding="utf-8"),
 "occulus_16_tabs_per_page_8_per_row":
    "TABS_PER_PAGE=16" in layout
    and "TABS_PER_ROW=8" in layout
    and "columnForIndex(index)" in layout
    and "rowForIndex(index)" in layout
    and "clampPage(int selected,int maxPage)" in layout,
 "occulus_real_two_row_tab_layout":
    "EclipseCP14OculusLayout.xForIndex(tabIndex)" in occulus
    and "EclipseCP14OculusLayout.yForIndex(tabIndex)" in occulus
    and "onPageChanged();" in occulus
    and "EclipseCP14OculusLayout.pageForIndex(b.getIndex())==page" in occulus,
 "occulus_sparse_registry_tabs_not_array_position":
    "filter(t -> t.index()==tabIndex)" in occulus
    and "Comparator.comparingInt(OcculusTab::index)" in occulus
    and "max().orElse(0)" in occulus
    and "pageForIndex(highest)" in occulus,
 "occulus_no_duplicate_widgets_or_unbounded_pages":
    "setActiveTab(activeTabIndex);\n            return;" in occulus
    and "if(page<=0)return;" in occulus
    and "if(page>=maxPage)return;" in occulus,
 "occulus_mouse_drag_and_zoom_offset":
    "super.mouseDragged(pMouseX-posX,pMouseY-posY" in occulus
    and "super.mouseScrolled(pMouseX-posX,pMouseY-posY,delta)" in occulus,
 "spellbook_hud_pixel_bounds_148x22":
    "scale(0.75f" not in bookHud
    and "selected < Math.min(SpellBookItem.ACTIVE_SPELL_SLOTS" in bookHud
    and "graphics.blit(TEXTURE, 0, 0, 0, 0, 0, 148, 22" in bookHud,
 "spellbook_prevents_negative_and_backup_selection":
    "cp14Selected<0||cp14Selected>=ACTIVE_SPELL_SLOTS" in book
    and "if(selected<0||selected>=ACTIVE_SPELL_SLOTS)return ItemStack.EMPTY;" in book
    and "return InteractionResultHolder.pass(itemInHand);" in book
    and "return InteractionResult.PASS;" in book,
 "spellbook_index40_off_by_one_fixed":
    "if (slot >= container.getContainerSize()) return ItemStack.EMPTY;" in book,
 "shape_group_gui_scaled_and_bounded_to_five":
    "getGuiScaledWidth()" in shape
    and "getGuiScaledHeight()" in shape
    and "Math.min(5,shapeGroups.size())" in shape,
 "20_main_source_cp14_game_tests_declared":
    counts==gameTests and sum(counts.values())==20
}
evidence={
 "checkpoint":"CP14 v2.81 SOURCE GATE ONLY",
 "checklist":checks,
 "CP14GameTests":counts,
 "gameTestsDefined":20,
 "gameTestsExecuted":0,
 "MinecraftClientGuiSmokeExecuted":False,
 "ForgeJava17BuildExecuted":False,
 "dedicatedServerGameTestVerified":False,
 "newWork":["Oculus screen page and sparse indexes",
            "Oculus mouse drag and scroll with GUI translation",
            "SpellBook HUD accurate 148x22 pixel scale",
            "ShapeGroup HUD scaled screen and max five cells",
            "SpellBook cast NBT boundary guards against storage/negative slots"],
 "stillNeeded":["build+client click behavior at several GUI scales",
               "real two-player SpellBook selection/casting",
               "all CP14 20 tests actually run",
               "original audio/renderer client smoke",
               "CP15 release and entire CP regression"]
}
(root/"cp14_v281_ui_source_evidence.json").write_text(
 json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
failed=[name for name,result in checks.items() if not result]
if failed:raise SystemExit("CP14 v2.81 SOURCE GATE FAILED: "+", ".join(failed))
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.280")!=1:
 raise RuntimeError("CP14 v2.81 version drift")
props.write_text(v.replace("mod_version=1.5.0-restored.280",
                           "mod_version=1.5.0-restored.281"),encoding="utf-8")
print("PASS CP14 v2.81 static UI source: Oculus + SpellBook + ShapeGroup; 20 Forge GameTests DECLARED, none run")
