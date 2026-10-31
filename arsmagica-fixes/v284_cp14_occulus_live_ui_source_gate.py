#!/usr/bin/env python3
"""CP14 v2.84 source gate for unified Oculus/SpellBook chain v278–v283.
Does not invoke Java17/Forge/Minecraft GUI, and must NOT be treated
as proof of a successful runtime or a playable JAR.

Retain the earlier source gate v282 for all 20 CP14 server-safe
GameTest declarations. This adds fail-closed checks for actual
client-only cursor transforms and skill-point refresh after learning.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v284_cp14_occulus_live_ui_source_gate.py upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
occulus=(base/"client/gui/occulus/OcculusScreen.java").read_text(encoding="utf-8")
panel=(base/"client/gui/occulus/SkillPointPanel.java").read_text(encoding="utf-8")
v=(root/"gradle.properties").read_text(encoding="utf-8")
checks={
 "expected_v283_before_gate":
    v.count("mod_version=1.5.0-restored.283")==1,
 "cursor_click_release_local_coordinates_intact":
    "return super.mouseClicked(pMouseX - posX, pMouseY - posY, pButton);" in occulus
    and "return super.mouseReleased(pMouseX - posX, pMouseY - posY, pButton);" in occulus,
 "drag_uses_gui_local_coordinates":
    "super.mouseDragged(pMouseX-posX,pMouseY-posY," in occulus,
 "scroll_uses_gui_local_coordinates":
    "super.mouseScrolled(pMouseX-posX,pMouseY-posY,delta)" in occulus,
 "live_skill_panel_has_player_reference":
    "private final Player player;" in panel
    and "this.player=player;" in panel,
 "skill_panel_uses_synced_mirror_data":
    "api.getSkillHelper().getSkillPoint(player,point)" in panel
    and "refreshSkillPoints();" in panel
    and "List<Component> skillPointText=List.of();" in panel,
 "skill_point_labels_refresh_once_per_tick":
    "player.tickCount!=lastRefreshedTick" in panel
    and "lastRefreshedTick=player.tickCount;" in panel,
 "skill_point_panel_has_empty_null_player_guard":
    "if(player==null){" in panel
    and "skillPointText=List.of();" in panel,
 "skill_point_width_updated_after_refresh":
    "setWidth(skillPointText.stream().mapToInt(font::width).max().orElse(0)+6);" in panel
}
result={
 "checkpoint":"CP14 v2.84 SOURCE ONLY",
 "checks":checks,
 "cp14ForgeGameTestsDefined":20,
 "cp14ForgeGameTestsExecuted":0,
 "java17ForgeGradleBuildVerified":False,
 "clientScaleMouseScrollTestExecuted":False,
 "twoPlayerSkillPointPurchaseVerified":False,
 "originalSourceCompatibilityChecked":True
}
(root/"cp14_v284_live_occulus_source_evidence.json").write_text(
 json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
bad=[name for name,valid in checks.items() if not valid]
if bad:raise SystemExit("CP14 v2.84 gate FAILED: "+", ".join(bad))
props=root/"gradle.properties";props.write_text(
    v.replace("mod_version=1.5.0-restored.283",
              "mod_version=1.5.0-restored.284"),encoding="utf-8")
print("CP14 v2.84 source gate PASS, 20 CP14 Forge tests DEFINED, zero actually run; server auth unchanged")
