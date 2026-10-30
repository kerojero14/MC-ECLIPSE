# CP12 Fortschritt v2.31 – Crystal Marker × CP6 Flicker (30.10.2026)

**STATUS: QUELLCODE-TEILMEILENSTEIN, NICHT CP12 DONE.** Dieser Entwicklungszweig enthält Python-Quellcode-Patches, keine angewendete und Forge-kompilierte Mod-JAR. Java 17 / Forge 47.4.10 / Minecraft 1.20.1 bleibt das Ziel.

## Neu seit v2.26

| Patch | Konkrete Implementierung |
| --- | --- |
| `v227_cp12_marker_flicker_item_transport.py` | Originales `FlickerOperatorItemTransport` anhand Benutzer-JAR `1.10.2-1.5.1-19` angepasst. Das vorhandene CP6-Habitat schaltet **bei tatsächlich verlinkten Crystal Markern** auf markergesteuerte Item-Transporte um, andernfalls bleibt CP6-Nachbarschaftstransport. Die Eingangsmodi 0 Import, 5 Regulate Multi, 6 Set Import, 8 Spell Export (Inverse-Filter), und die Ausgangsmodi 1 Export, 2 Like Export, 3 Set Export, 4 Regulate Export, 5 Regulate Multi, 7 Final Destination, 8 Spell Export (gefiltert/reguliert) haben reale Entscheidungslogik. Originaler Leere-Filterfehler aus v225 korrigiert. |
| `v228_cp12_marker_transport_gametests.py` | Fünf Testdefinitionen: historische Rollen, Filterlimits, 1 realer Transfer, Energieverweigerung mit Rollback, volle Kiste ohne Itemverlust. |
| `v229_cp12_marker_arcane_batch.py` | Im Original bytecode-geprüft: zusätzliche Arcane-Flicker-Jars erhöhen **die Itemanzahl um 32 je Upgrade pro Vorgang** (ohne Arcane: 1). Gebundener Batch mit realem source/destination Forge-ItemHandler, 10 Etherium pro tatsächlichem Vorgang, Rollback bei Energiemangel, Regulate-Caps verhindern Mengenüberschreitungen. Drei weitere GameTest-Definitionen. |
| `v230_cp12_original_crystal_marker_ghost_gui.py` | Historische 3×3-Filter-Ghost-Slots bei (62,19), echtes Forge-Menü/Screen, Original-256×256-`crystalMarker.png` aus angehängter Original-JAR, Servervalidierung. Rechtsklick verbraucht **keine echten Items mehr**, Ghost-Filter lassen sich nicht abziehen/duplizieren. Links-/Rechtsklick belegt Itemtyp bzw. Menge, Regulate-Grenzen bis 128 Ghost-Items. |
| `v231_cp12_marker_ghost_menu_gametests.py` | Vier weitere Tests: 9+36 Menüslots, Ghost-Item bleibt beim Spieler, gezählte Regulate-Filter und NBT, Ghost-Entnahme erzeugt keine Items. |

## Status Matrix

| CP12-System | Quellcode | Forge-Laufzeit |
| --- | --- | --- |
| Air Sled / Air Guardian Drop | v2.16–2.22 geschrieben | Nicht bestätigt |
| Magic Broom / 10 Slots / Chest | v2.17–2.22 geschrieben | Nicht bestätigt |
| Slipstream / 50 Block / 0.25 Etherium | v2.19–2.20 geschrieben | Nicht bestätigt |
| Everstone / Redstone-Ketten / Fassade-NBT | v2.23–2.24 geschrieben, originale Textur | Nicht bestätigt |
| Crystal Marker / 9 Modi / Ghost-Filter / CP6 ItemTransport | v2.25–2.31 geschrieben | Nicht bestätigt |
| Seer Stone | Bereits CP8 v1.60–v1.66, keine Doppelregistrierung | Nicht bestätigt |

**32 CP12-Forge-GameTests im Java-Quellcode definiert, null ausgeführt.** Die source-only Gates wurden *geschrieben*, ihre Ausführung und Ergebnisse sind nicht bestätigt. Die Patches v216–v231 wurden in den manuellen Workflow `.github/workflows/arsmagica-legacy-integration.yml` in Versionsreihenfolge eingetragen. Es wurde **kein GitHub-Workflow gestartet**.

## Was CP12 weiterhin vom Abschluss trennt

1. Original `TileEntityCrystalMarkerSpellExport`: Automatische Altarsuche im Bereich ±10 Blöcke, Rescan alle 600 Ticks, Filteraktualisierung alle 100 Ticks aus `getNextPlannedItem`. Die Transportrollen für Modus 8 sind vorbereitet, aber diese historische Filterdatenquelle ist **noch offen**.
2. Vollständige historische Crystal-Marker-Crafting-Matrix und Upgrades über die drei Crystaltier-Stufen; **keine erfundenen Survival-Rezepte**.
3. Slipstream über das gesamte CP4-PowerNode/Conduit-Netz statt nur Nachbarblöcke; Mehrspieler-Etherium-Billing prüfen.
4. Everstone echtes dynamisches Sample-Facade-Rendering und historischer Repair-Configwert; Dimensionstransfer CP7 vs CP12 auditieren.
5. Tatsächliche Patch-Anwendung, Python-Syntaxcheck, vollständiger Gradle-Forge-Build und 32 GameTests, dedizierter 2-Spieler-Survival-/Save-/Restart-Lauf; erst dann `CP12 DONE`.

## Noch vor uns

Der Endplan reicht **bis CP15**. Nach dem laufenden CP12 folgen **CP13** (Weltgenerierung/Witchwood/Journal), **CP14** (GUI, Assets, Modelle, Ton, Animationen) und **CP15** (JEI/Modpack, Multiplayer, Testfreigabe, Release). Das sind **drei zukünftige CPs bzw. vier inklusive des laufenden CP12**. Frühere CP1–CP11-Quellcode-Meilensteine sind nicht automatisch vollständig Forge-/Survival-abgenommen.

Lokaler manueller Build mit Java 17 auf vollständig synchronisiertem GitHub-Checkout:

```bash
python3 arsmagica-fixes/build_without_actions.py --reset-upstream --gametest
```

**Kein getestetes Build, kein Release-JAR, keine 1:1-Originalfreigabe.**
