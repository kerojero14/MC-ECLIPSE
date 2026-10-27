# CP6 v1.13 – historischer Flicker-Habitat-Slot (Source-Stand)

Ziel: 1.20.1 / Forge 47.4.10 / Java 17, Mod-ID `arsmagicalegacy`.

## Originalbefund
`ContainerFlickerHabitat` aus `ArsMagica2-1.10.2-1.5.1-19.jar` deklariert genau einen Slot, Position x79/y47, Stacklimit 1. Ein normales Habitat erlaubt Flicker Jar oder Focus; Upgrade-Habitats nur Jar. Das ursprüngliche Habitat besitzt eine gespeicherte `flickerJar`-ItemStack-Instanz.

## In diesem Sprint tatsächlich committet
- `v113_cp6_habitat_one_slot.py`: ergänzt eine echte `ItemStackHandler(1)`-Instanz im vorhandenen `FlickerHabitatBlockEntity`; Stacklimit 1, aktuell nur bereits registrierte `FlickerFocusItem`-Instanzen.
- Persistenz über `eclipse_flicker_single_slot`, defensive Datenprüfung bei NBT-Neuladen, `ForgeCapabilities.ITEM_HANDLER` mit `LazyOptional`-Invalidierung und -Wiederherstellung.
- Vier Forge-GameTests im Source: Slotgrenze, Item-Rejektion, Entnahme, NBT-Roundtrip inklusive gespeichertem Focus-Modus. Kein Testlauf bestätigt.
- Statischer Quellcode-Prüfer `test_v113_cp6_habitat_slot_source.py`.
- Beide GitHub-Workflows tragen v1.13 direkt nach v1.12 ein; `workflow_dispatch` bleibt aktiviert, kein automatischer CI-Run.
- Versionsziel `1.5.0-restored.113`.

## Bewusst noch offen – CP6 **nicht** abgeschlossen
- Kein registrierter Flicker Jar / kein Fangvorgang, keine Affinität. Deshalb noch **keine** Jar-Unterstützung in `isItemValid`; der derzeitige Focus-Slot ist eine echte, aber noch nicht vollständig über die originale GUI bedienbare Teilimplementierung.
- Original-Container/GUI-Aktionen, Upgrade-Habitat-Variante, direkte Slot-Bedienung, Lure/EntityFlicker, Redstone/Keystone/Marker-Details.
- Der bisherige Modus-Operator kann noch unabhängig vom Inventarslot gesetzt werden; keine falsche Behauptung einer bereits komplett verbundenen Slot-Steuerung.
- Weiterhin kein nachgewiesener Forge-Java17-Build, keine ausgeführten Forge-GameTests oder Multiplayer/Survival-Abnahme; keine JAR erstellt.

Die Priorität für v1.14 ist deshalb die tatsächliche Slot-Bedienung über den Habitat-Block, die sichere Inventarrückgabe beim Abbau und die echte Jar-Registrierung.
