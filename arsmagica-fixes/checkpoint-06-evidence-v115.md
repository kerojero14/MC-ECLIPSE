# 🔮 CP6 v1.13–v1.15 – Flicker-Habitat, Jar, Lure und Original-GUI

**Zielplattform:** Minecraft 1.20.1 / Forge 47.4.10 / Java 17 / Mod-ID `arsmagicalegacy`

**Ehrlicher Status:** Alle Änderungen liegen als aufeinander folgende Python/Java-Quellcode-Patches auf dem Branch. Die beiden Workflows bleiben `workflow_dispatch`; weder Forge-Kompilierung noch GameTests/Survival/Multiplayer-Abnahme wurden in dieser Runde ausgeführt. **CP6 ist nicht abgeschlossen. Keine JAR erzeugt.**

## Historische Verifikation

Historische Referenz: Nutzer-JAR `ArsMagica2-1.10.2-1.5.1-19.jar` mit SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

- `am2.container.ContainerFlickerHabitat`: **exakt ein Maschinen-Slot**, Index 0, Position **79/47**. Darin passt ein Flicker Jar oder ein Flicker Focus; im Upgrade-Zustand nur ein Jar. Maximaler Stack 1.
- `am2.blocks.tileentity.TileEntityFlickerHabitat`: `getSizeInventory()` = 1; `updateOperator(ItemStack)` wird bei Menüende genutzt.
- `am2.blocks.tileentity.TileEntityFlickerLure`: Redstone-Signal, **5 %** Zufallschance pro Server-Tick, **20** Power pro Erzeugung, Fangroutine alle **200 Ticks**, kardinale Nachbarinventare.
- `am2.items.ItemFlickerJar`: Jar-Affinität im Original per Item-Subtyp/Metadaten; im 1.20.1-Port per Item-NBT. Die Unterschiede sind bewusst dokumentiert.
- Historische Original-GUI 256×256 und Jar-Bottle-Sprite aus der Original-JAR wurden separat als Base64 archiviert.

## Quellcode

**v1.13 `v113_cp6_habitat_slot_jar.py`:** Registriert `flicker_jar` als echtes Item, implementiert `EclipseFlickerJarItem` mit validierter Affinität und `fill()`. Das Habitat erhält einen echten **`ItemStackHandler(1)`**, eingeschränkte Itemtypen, Capability-Lifecycle (`invalidateCaps`/`reviveCaps`), NBT-Persistenz `eclipse_flicker_control`, und die Operatorwahl stammt aus einem tatsächlich eingesetzten Focus. Interaktion zum Einlegen, Entnehmen und kontrolliertem Itemdrop beim Blockabbau. Unbestätigte Arbeit, nicht als vollständig getestet markiert.

**v1.14 `v114_cp6_lure_flicker_capture.py`:** Registriert `EclipseFlickerEntity` und Entity-Attribute, bewahrt Affinität in Entity-NBT und synchronisierten Daten, fügt aktiv tickenden Lure mit Redstone- und Etherium-Bedingungen, gewichteter Affinitätsauswahl und tatsächlicher Capture-Logik über benachbarte Forge-IItemHandler hinzu. Keine kostenlosen Jar-Items; Fang erfordert echte vorhandene Leer-Jars. Das 3D-Modell/Renderer benutzt als Übergang Bat-Technik; **noch kein originales Flicker-Modell**.

**v1.15 `v115_cp6_habitat_menu_original_art.py`:** Server-Container `EclipseFlickerHabitatMenu` mit nur einem kontrollierten Slot und echten Inventaraktionen; `MenuProvider`, serverseitiges `NetworkHooks.openScreen`, 8-Block-Reichweitenprüfung, Shift-Click, registrierter `MenuType` und `MenuScreens`. GUI zeichnet die archivierte **originale Flicker-Habitat-Grafik**, Jar verwendet das echte historische Bottle-Frame statt Vanilla-Platzhalter. Jar in Creative sichtbar. Temporärer Bat-Renderer bekommt einen expliziten, für Bat-Unterklassen gültigen Generics-Adapter, damit der `EclipseFlickerEntity`-Typ für die Client-Registrierung passt.

**v1.15 GameTests:** `v115b_cp6_habitat_jar_lure_gametests.py` definiert **acht** neue in-world-Forge-GameTests für Ein-Slot-Grenze, aktive Focus-Wahl, unerlaubte Items, Entnahme, Jar-Affinität, Jar-NBT-Neuladen, Entity-Affinität, Redstone-aus-Sicherheit. Damit insgesamt **17** CP6-Forge-GameTests als Source-Dateien (5 + 4 + 8). **0 wurden in dieser Reihe ausgeführt.** `test_v115_cp6_habitat_jar_lure_gate.py` kontrolliert Source-Klassen/Registrierungen und echte PNG-Dateien statisch.

## Bekannt offen

1. Originalgetreue Upgrade-Habitat-Unterscheidung und Affinitätswirkungen vollständig durchsetzen, nicht nur Nachbar-Affinitäten lesen. Die historische Regel „Upgrade nur Jar“ ist noch nicht vollständig verdrahtet.
2. Ursprüngliche EntityFlicker-Fluganimationen, Originalrenderer statt temporärem Bat-Modell, Mob-AI-Fidelity.
3. Alle 13 Flicker-Operatoren mit echten Affinitäts-, Marker-, Timing- und Etherium-Integrationsläufen prüfen.
4. Lure-Zustand nach Serverneustart, Automationsinsertion bei modifizierten Inventaren, Interaktions- und Multiplayer-Tests.
5. Die Original-Zutaten/Rezepte des Flicker Jars, die mehrstufige Flicker-Capture-/Lure-Interaktion und alle Spezialeffekte verifizieren; bei fehlenden historischen Rezeptdaten **keine** erfinden.
6. Power-Rückerstattung im seltenen Fall, dass ein externer Forge-Inventarhandler oder Entityspawn nach Simulation/Entnahme fehlschlägt. Keine Volltransaktionsgarantie gegenüber beliebigen Mod-Handlern.
7. Java-17-/Forge-47.4.10-Kompilierung, echter GameTestServer, Survival, dedizierter Server, zwei Spieler. Erst am Ende nach Freigabe eine JAR.

**Ausführungsreihenfolge** in beiden manuellen Workflows: v1.12 → v1.13 → v1.14 → v1.15 → v1.15b GameTests → v1.15 Source-Gate.
