# Ars Magica Restoration – CP6 v1.12: historischer Habitat-Betrieb

**Ziel:** Minecraft 1.20.1, Forge 47.4.10, Java 17, `arsmagicalegacy`. **Stand:** Java-Patch auf dem Integrationsbranch; weder kompilierter Forge-Build noch ausgeführte GameTests.

## Vergleich mit Ars Magica 2 (Minecraft 1.10.2)

Historische Referenz: `ArsMagica2-1.10.2-1.5.1-19.jar` (SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`).
Javap-Analyse der ursprünglichen `FlickerOperatorItemTransport`, `FlickerOperatorLight` und `FlickerOperatorInterdiction`/`Containment` ergab die `PowerPerOperation`-Werte 10, 0, 5.

| Basisoperator | Original | Bisheriger ECLIPSE-Source-Port | v1.12-Source |
| --- | ---: | ---: | ---: |
| Item Transport | 10 | 5 | 10 Etherium, erst nach wirklicher Entnahme |
| Light | 0 | 4 | 0 Etherium, echte persistente Lichtplatzierung |
| Interdiction | 5 | 6 | 5 Etherium, nur bei vorhandenen Zielen |

Auch `TileEntityFlickerHabitat` und `ContainerFlickerHabitat` wurden mit `javap -c -p` inspiziert. Das 1.10.2-Habitat hatte **genau einen Inventarslot (Index 0)**. Der Slot akzeptierte im Haupt-Habitat Flicker Jar **oder** Flicker Focus; für Upgrade-Habitats war nur Flicker Jar erlaubt. Daher sind beliebig viele Filter/Foci-Slots **nicht** Teil der historischen Originalmechanik. Dieser Einzel-Inventarslot ist in v1.12 **noch nicht** portiert und bleibt als CP6-Folgeaufgabe ausdrücklich offen.

## Quellcode-Arbeiten

- `v112_cp6_habitat_base_cost_integrity.py` patcht zwei bestehende Java-Klassen (`FlickerHabitatBlockEntity` und `EclipseFlickerOperators`) mit Drift-Prüfung der realen Quelltext-Anker.
- Light behält seine gespeicherte Licht-Position und die sichere `clearLight`-Funktion. Der erfundene Etheriumverbrauch wird entfernt.
- Interdiction verwendet den bereits historisch geprüften `originalOperationCost(2)` (5).
- Item Transport nutzt `originalOperationCost(0)` (10). Source-/Target-`IItemHandler` werden auf maximal 54 Slots begrenzt, die tatsächliche Ein-Item-Extraktion wird vor Abbuchung mit Preview/NBT verglichen und an der Destination erneut simuliert.
- Bei unerwartetem Stack, fehlendem Etherium oder Teil-/Fehlinsertion wird der tatsächlich entnommene Itemrest dem Originalhandler zurückgegeben und nur das nicht einfügbare Restitem in der Welt abgelegt. Keine erfundenen Rückgabestacks.
- `v112b_cp6_base_operator_gametests.py` ergänzt **vier** Forge GameTest-Methoden: Light ohne Energie, Platzierungsblockade, keine Löschung fremder Blöcke, korrekte Bereinigung eigener Lichter.
- `test_v112_cp6_base_operator_source_gate.py` prüft zehn Eigenschaften am tatsächlich gepatchten Java-Quelltext und erfasst das unbestätigte Build-/Runtime-Ergebnis in `cp6_v112_source_evidence.json`.
- Version: `1.5.0-restored.112`, unmittelbar nach `v111_cp6_butchery_reserve.py`.
- Beide CI-Workflows bleiben ausschließlich `workflow_dispatch`; Patch, GameTest-Quelle und Source-Gate sind in genau dieser Reihenfolge eingebunden.

## Ungetestet und offen

Die vier neuen GameTests sind **definiert, nicht ausgeführt**. Forge-Java17-Compile, tatsächliche Simulation in Survival und Multiplayer sowie Server-Restart/Chunk-Persistenz bleiben offen. Die Rückgabe bei Mod-Inventaren kann nur im Gameplay/Forge-Test vollständig validiert werden; bereits abgebuchte Etherium-Energie kann bei einem fremden Handler, der zwischen Simulation und Commit anders reagiert, noch verloren gehen – keine Behauptung einer vollständigen modübergreifenden Transaktion.

Außerdem offen: originaler Ein-Slot-Flicker Jar/Focus mit vollständiger Menüsteuerung, Marker-Prioritäten, Affinitäts-Upgrades, Power/Redstone-Vertragsabgleich, Lure/EntityFlicker/Flicker Jar, 13-Operator-Integrationstests und Original-Animationen.

**Keine Release-JAR erstellt. CP6 bleibt PARTIAL.**
