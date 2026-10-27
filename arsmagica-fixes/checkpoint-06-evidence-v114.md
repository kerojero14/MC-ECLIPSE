# CP6 v1.14 – Fokus-Interaktion und Original-Slot

**Plattform:** Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · Mod-ID `arsmagicalegacy`.

## Tatsächlich gespeicherte Änderungen (v1.13–v1.14)

Die historische `ContainerFlickerHabitat` der Original-JAR nutzt einen einzigen Inventarslot (x79/y47, Limit 1). Für das Haupt-Habitat sind Flicker Focus und Flicker Jar vorgesehen, für Upgrade-Habitats Jar. Der Port hat nun für vorhandene registrierte Flicker Foci:

- `v113_cp6_habitat_one_slot.py`: echtes `ItemStackHandler(1)` im `FlickerHabitatBlockEntity`, serverpersistente NBT-Serialisierung, Forge-ItemHandler-Capability, Lifecycle von `LazyOptional`, Focus-Itemvalidierung.
- `v114_cp6_focus_slot_interaction.py`: Rechtsklick setzt **ein echtes Focus-Item** ein (Creative ausgenommen beim Abzug), schleichen + leere Hand entnimmt; beim Habitat-Abbau werden eventuell eingelagerte Focus-Items als reale Drops erzeugt. Bei Entfernen des Focus wird gesetztes temporäres magisches Licht abgeräumt.
- Der Tick-Dispatcher leitet den aktiven Modus aus dem gespeicherten Focus-Item ab und stoppt ohne einen eingesetzten Focus. Kein Ghost-Operator nur aufgrund eines alten Moduswertes.
- `v113b_cp6_habitat_inventory_gametests.py`: vier Forge-GameTests in Java-Quelle (Slotzahl/Limits, Abweisung falscher Items, Focus-Extraktion, NBT-Roundtrip) – **nicht ausgeführt**.
- `test_v113_cp6_habitat_slot_source.py` und `test_v114_cp6_focus_slot_interaction.py` prüfen Source-Anker. Diese statischen Prüfungen ersetzen keine Forge-Build- oder Runtime-Abnahme.
- Quellversion `1.5.0-restored.114`. Beide GitHub-Workflows führen v1.12, v1.13, v1.14 in Reihenfolge aus und bleiben rein manuell.

## Wichtige Grenzen

**CP6 ist ausdrücklich noch nicht abgeschlossen.** Der historische Jar, EntityFlicker, Lure-Fang-/Freilassmechanik, tatsächliches Jar/Focus-Menü mit Upgrade-Affinitäten, originalgetreue Redstone- und Keystone-Regeln, originale Animationen und weitere 13-Operator-Abnahmen fehlen. Der Fokus-Slot ist jetzt direkt spielbar, ersetzt aber kein vollständiges historisches Menü. Bei Modded-ItemHandlern, die zwischen Simulation und tatsächlichem Commit abweichen, verbleiben Risiken.

**Keine Forge-47.4.10-Kompilierung**, **0 CP6-GameTests ausgeführt**, keine echte Survival-/Mehrspieler-Abnahme, **keine JAR gebaut**.

## Nächster Implementierungsblock

Die historischen `ItemFlickerJar`, `EntityFlicker` und `TileEntityFlickerLure` anhand der Benutzer-Original-JAR portieren, inklusive realer Registrierung, Item-NBT (Affinity) und Fangmechanik. Danach ein echtes Habitat-Container/Menu/Screen- und Upgrade-System. Erst erfolgreiche Java/Forge-, Survival- und Multiplayer-Tests ermöglichen die Kennzeichnung `CP6 DONE`.
