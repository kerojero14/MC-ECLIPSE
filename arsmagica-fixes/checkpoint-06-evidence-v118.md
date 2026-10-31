# CP6 v1.18 – Flicker-Habitat, Jar, Lure, Operator-Timing

**Minecraft 1.20.1, Forge 47.4.10, Java 17, Mod-ID `arsmagicalegacy`.**

## Aktive Quellcode-Pipeline

Die beiden manuellen GitHub-Workflows verwenden genau **eine** Patch-Kette nach v1.12:

1. `v113_cp6_habitat_slot_jar.py` – ein echter Focus-/Jar-Slot mit Forge-IItemHandler, NBT, Einlegen/Entnehmen
2. `v114_cp6_lure_flicker_capture.py` – EntityFlicker und Lure mit Redstone, Etherium, gewichteten Affinitäten und echter Jar-Fangaktion
3. `v115_cp6_habitat_menu_original_assets.py` – autorisiertes One-Slot-Forge-ContainerMenu, Original-GUI und archivierte Originaltexturen (SHA256-Prüfung)
4. `v116_cp6_jar_recipe_gametests.py` – historisches Flicker-Jar-Rezept und sieben Forge GameTests
5. `v117_cp6_filled_jar_visual_creative.py` – unterscheidbare leere/befüllte Jars und Creative-Registrierungen
6. `v118_cp6_historical_timing_upgrades.py` – Power-Timing der 13 Operatoren, benachbarte Lightning-Jars
7. `v118b_cp6_timing_gametests.py` – fünf weitere Forge GameTests
8. `test_v118_cp6_integration_source_gate.py` – statische Prüfung von Quellcode, Rezepten, historischen PNG-Hashes und GameTests

Bei der parallelen Entwicklung wurden alternative v1.15-Skripte erstellt. **Nur die oben genannte Kette ist in den Workflows aktiv.** Die alternative Datei `v115_cp6_habitat_menu_original_art.py` sowie ihre zusätzlichen v1.15b-Tests sind ausdrücklich **nicht** gleichzeitig aktiv, damit identische Java-Klassen und Registrierungen nicht doppelt erzeugt werden. Die aktuelle Workflowreihenfolge wurde auf beiden Dateien geprüft.

### Originaltreue und Sicherheit

- Historische `ContainerFlickerHabitat`-Ein-Slot-Position **(79,47)**, max. 1 Item. Focus und Flicker Jar sind reale, durch den Server geprüfte Gegenstände.
- Originale `FlickerHabitat.png`-GUI, Flicker-Jar-Bottle und Captured-Flicker-Overlay aus der Nutzer-JAR.
- Lure mit **5%-Erzeugungsprüfung pro Tick**, **20 Etherium**, Redstone und wirklichem Fang in benachbarte Inventar-Jars. Keine künstlich erzeugten befüllten Jars ohne Entnahme echter Leer-Jars.
- Historisches Flicker-Jar-Shaped-Rezept (laut ursprünglicher `AMRecipes`-Analyse): `NWN / G G /  G `.
- Per-Operator-Timer statt pauschalem 40-Tick-Intervall, Lightning-Affinität aus echten benachbarten gefüllten Jars, nicht aus Clientzustand.
- Der temporäre Bat-Renderer hat einen expliziten generischen Adapter für `EclipseFlickerEntity extends Bat`. **Originales 3D-Modell noch ausstehend.**

### Test- und Release-Status

| Nachweis | Stand |
| --- | --- |
| CP6-Forge-GameTests in aktiver Quellcode-Pipeline | **21 definiert** (5 + 4 + 7 + 5) |
| CP6-Forge-GameTests erfolgreich ausgeführt | **0 nachgewiesen** |
| Statisches CP6-Source-Gate | im manuellen Workflow eingebunden, noch nicht ausgeführt |
| Forge-Java17-Kompilierung der v1.18 | **nicht nachgewiesen** |
| Dedizierter Server, Save/Reload, Multiplayer, Survival | **nicht abgenommen** |
| Finales JAR | **nicht gebaut** |

### Offene Paritätslücken

Die historische Upgrade-Habitat-Regel (nur Jar, insbesondere der tatsächliche Upgrade-Modus) und sämtliche Affinitätseffekte sind nicht vollständig restauriert; Redstone-/Power-Edge-Cases und sämtliche Operator-Spezialeffekte benötigen In-World-Abnahme. Die neu erzeugte Flicker-Entity verwendet vorläufig Bat-Modelle/Animationen, nicht das ursprüngliche Modell. Das Material ist ein Source-Port, keine als funktionierend freigegebene Release-Mod.

**GitHub-Action-Quota:** Beide Integrations-Workflows bleiben ausschließlich `workflow_dispatch`; absichtlich keine Actions gestartet.
