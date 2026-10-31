#!/usr/bin/env python3
"""Paket 1 v2.90 strict SOURCE gate for CP1 + CP2.
No Forge compilation or in-game acceptance is implied by PASS.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v290_cp1_cp2_safety_source_gate.py upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
menu=(base/"common/block/inscriptiontable/InscriptionTableMenu.java").read_text(encoding="utf-8")
screen=(base/"client/gui/inscriptiontable/InscriptionTableScreen.java").read_text(encoding="utf-8")
spell=(base/"common/spell/Spell.java").read_text(encoding="utf-8")
testpath=base/"test/EclipseCP1CP2FinalSafetyGameTests.java"
tests=testpath.read_text(encoding="utf-8") if testpath.is_file() else ""
props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
checks={
 "version_is_v289":v.count("mod_version=1.5.0-restored.289")==1,
 "inscription_bounds_fail_closed":all(x in menu for x in (
  "pIndex < 0","pIndex >= slots.size()","!stillValid(pPlayer)")),
 "legacy_book_writing_retained":all(x in menu for x in (
  "table.saveRecipe(stack).orElse(stack.copy())",
  "slot.set(ItemStack.EMPTY)")),
 "client_gui_resets_after_book_removed":all(x in screen for x in (
  "if (screen.hadBook) {","screen.clearEditorAfterWriting();",
  "screen.writtenBookTaken = true;")),
 "no_old_client_recipe_validity_race":"screen.hadBook && screen.menu.getSpellRecipe()" not in screen,
 "spell_modifier_empty_guards":all(x in spell for x in (
  "if (pwm.isEmpty()) return List.of();",
  "if (shapesWithModifiers.isEmpty()) {",
  "pwm.clear();")),
 "valid_spell_modifier_merge_unchanged":all(x in spell for x in (
  "tmp.addAll(last.getSecond());",
  "tmp.addAll(pwm.remove(0).getSecond());")),
 "five_new_real_Forge_GameTest_methods":tests.count("@GameTest(")==5,
 "cp1_inventory_negative_tests":all(x in tests for x in (
  "inscriptionInvalidSlotIndicesCannotCrash",
  "inscriptionFullInventoryRetainsBook")),
 "cp2_invalid_and_positive_spell_tests":all(x in tests for x in (
  "missingComponentCannotCrashModifierEvaluation",
  "emptyShapeGroupCannotCrashModifierEvaluation",
  "legitimateShapeAndComponentStillHaveModifiers")),
 "server_safe_test_class":"import net.minecraft.client." not in tests,
}
report={
 "checkpoint":"Paket 1 CP1+CP2 v2.90 SOURCE ONLY",
 "checks":checks,"newForgeGameTestsDefined":5,"newForgeGameTestsActuallyExecuted":0,
 "java17ForgeBuildVerified":False,"survivalFirstSpellVerified":False,
 "all119OriginalPartsFunctionallyVerified":False,"multiplayerVerified":False,
 "finalJarReady":False}
(root/"cp1_cp2_v290_safety_source_evidence.json").write_text(
 json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
failed=[k for k,passed in checks.items() if not passed]
if failed:raise RuntimeError("CP1+CP2 source gate failed: "+", ".join(failed))
props.write_text(v.replace("mod_version=1.5.0-restored.289",
                           "mod_version=1.5.0-restored.290",1),encoding="utf-8")
print("CP1+CP2 v2.90 SOURCE PASS: 5 GameTests defined, 0 executed; original mechanics/runtime still pending")
