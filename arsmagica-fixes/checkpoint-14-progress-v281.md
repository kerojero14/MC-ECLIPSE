# CP14 – Oculus-, SpellBook- und HUD-Korrekturen – v2.81

**Stand:** 31. Oktober 2026  
**Ziel:** Minecraft 1.20.1, Forge 47.4.10, Java 17  
**Branch:** `audit/arsmagica-v080-cp3-survival-acceptance` in `kerojero14/MC-ECLIPSE`  
**Status:** **PARTIAL – SOURCE-MILESTONE v2.81.** Noch **kein bestätigter Build, kein aktueller Playtest, keine neu kompilierte spielbare JAR**.

## Änderungen in v2.78 bis v2.81

| Patch | Umsetzung | Beobachtete Ausgangslücke |
| --- | --- | --- |
| `v278_cp14_occulus_pagination_input_fix.py` | **Oculus**: zwei getrennte Reihen à acht Tabs pro Seite; Sichtbarkeit der 16 passenden Tabs bei Fensteröffnung und Seitenwechsel. Berechnung von MaxPage anhand tatsächlicher OcculusTab-IDs statt nur Registry-Länge; Zuordnung nach `tab.index()` statt Array-Ordinal für Mod-/Datapack-Erweiterungen. Aktive Markerposition über die selben Koordinaten. Schutz vor doppelt hinzugefügten Widgets beim verschachtelten `init()`. Begrenzte nächste/vorige Seite, Drag- und Zoom-Mauskoordinaten relativ zum tatsächlich verschobenen GUI. Reine Client-UI-Verbesserung, keine SkillPoint- oder Serverpaketänderung. | Vorher wurden Tab 8–15 auf denselben X-/Y-Positionen wie 0–7 gezeichnet, die erste Seiten-Sichtbarkeit nicht gesetzt und Tab-IDs fälschlich als Arrayposition verwendet. |
| `v279_cp14_spellbook_shape_group_hud_and_slot_safety.py` | **SpellBook HUD**: Zeichnet den originalen 148×22-Pixel-Streifen in exakt den vorhandenen BetterHudLib-Bounds, ohne 0,75-Skalierung. Nur acht aktive Slots und gültiger Selektor 0–7. **ShapeGroup HUD**: GUI-skalierte Koordinaten statt Bildschirm-Rohpixel; maximal fünf Shape-Gruppen im vorhandenen Layout. **SpellBookItem**: Off-by-one bei `getSpell(book, 40)` behoben; korrupte `SelectedSlot`-NBT (negativ oder Backup-Slots 8–39) verhindert gültige Zauber-Ausführung oder falsche Slot-Manipulation beim Rechtsklick. Serverklicks bleiben autoritativ, keinerlei neue Packet-/Menu-IDs. | Raw-Pixel-Layoutfehler bei GUI-Scale, zu klein gezeichnetes Buch-HUD und potenzieller Inventar-Indexabsturz. |
| `v280_cp14_occulus_spellbook_gametests.py` | Sechs echte `@GameTest`-Methoden im **main Java Source Set**: Oculus Seite 0, zweite Reihe, stabile ID/Page-Grenzen, Clamping, SpellBook Gesamtslot-Limit und ungültige selektierte Backup-/Negative-IDs. Enthält **keine Client-Imports** und ist somit in einem Dedicated GameTestServer auffindbar. | Zahlen-/NBT-Regressionen lassen sich ohne Client-HUD im Forge-Testserver prüfen. |
| `v281_cp14_occulus_spellbook_source_gate.py` | Fail-closed Source-Gate: Oculus-, Book- und ShapeGroup-Java-Anker, neues 16/8-Layout, keine 0,75-HUD-Skalierung, sichere Slot-Guards sowie **20 CP14 GameTest-Deklarationen** (5 v267 + 3 v269 + 6 v271 + 6 v280). Schreibt `cp14_v281_ui_source_evidence.json`, erhöht bei bestandener SOURCE-Prüfung die Gradle-Modversion auf `1.5.0-restored.281`. | Fehlende wirkliche Quellcode- und Screenshot-Abnahme war noch offen. |

## Patch-Chain-Konsistenz

GitHub-Workflow `.github/workflows/arsmagica-legacy-integration.yml` enthält **v263–v281 in numerischer Reihenfolge** nach der CP13-Kette. Neue vier Skripte werden via `python3 -m py_compile` syntaxgeprüft, nacheinander ausgeführt und das `v281`-Source-Gate ausgeführt, **bevor** der bereits vorhandene Forge-Gradle-`build`- und `runGameTestServer`-Abschnitt startet. **Diese GitHub-Actions-Kette wurde nicht ausgeführt.**

Die v278-Anchor-Ersetzungen wurden separat in einem Textvergleich gegen die Original-1.20.1-`OcculusScreen.java` (13 eindeutige Quelltextstellen) und die v279-Ersetzungen gegen die drei tatsächlichen Upstream-`SpellBookHUD`, `ShapeGroupHUD` und `SpellBookItem` (7 eindeutige Quelltextstellen) überprüft. Das bestätigt Anker-Passung, **nicht** Java-Kompilation, echte GUI-Interaktion oder Multiplayer-Survival.

## CP0 bis CP15 – Quelle der aktuellen Projektübersicht

Der komplette CP-Status steht in `arsmagica-fixes/CP_STATUS_TRACKER.md`. **Kurzfassung:** CP0–CP3 sind teilweise; CP4–CP8 haben überwiegend fertigen Quellcode ohne aktuelle Runtime-Abnahme; CP9–CP10 sind umfangreich, aber teilweise; CP11 hat einen weitgehend abgeschlossenen Quellcode-Umfang; CP12–CP14 sind in Arbeit beziehungsweise noch nicht abschließend getestet; CP15 (echte Release-/Multiplayer-Abnahme) fehlt. **Kein CP darf allein aufgrund vorhandener Python-Patchskripte als nachweislich spielbar deklariert werden.**

## Verbleibende CP14- und Release-Gates

1. **Java-17 ForgeGradle tatsächlich erfolgreich ausführen**, volle GameTest-Regression für CP0–CP14, einschließlich **20 CP14 Tests**, und dedicated server booten.
2. **Oculus real testen**: erstes Fenster, 16+ Tabs, Seite vor/zurück, SkillPoint-Kauf, Scroll/Drag, Ressourcenpaket an/aus, unterschiedliche GUI-Skalierungen.
3. **SpellBook real testen**: Haupt-/Nebenhand, acht echte aktive Slots und 32 Backup-Slots, validiertes `SelectedSlot`-NBT, Shift-Rechtsklick, Zauberwechsel, Multiplayer-Synchronisierung.
4. **Boss-/Flicker-Animationen** und 110 Originalsound-Dateien im Client prüfen; Originalaudio vorhanden heißt nicht automatisch alle 110 Soundauslöser 1:1 vorhanden.
5. **CP13-Weltgenerierung** und CP15-Langzeit-/Mehrspieler-Survival samt sicherer Save-/Reload-/Migration-Behandlung und finaler Forge-JAR bleiben offen.

**Abnahmeentscheidung:** CP14 bleibt **PARTIAL v2.81**, 20 Forge GameTests definiert, **null in dieser Arbeitssitzung ausgeführt**.
