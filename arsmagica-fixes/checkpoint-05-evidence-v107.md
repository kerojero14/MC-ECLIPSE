# Ars Magica CP5 v1.07 – echte benachbarte Lager + Rezept-Favoriten

**Datum:** 27. Oktober 2026 · **Mod:** Minecraft 1.20.1 / Forge 47.4.10 / Java 17 / `arsmagicalegacy`

**Ausgangslage:** Alle sechs historischen CP5-Geräte besitzen seit v1.05 echte Block-, BlockEntity-, Menü-, Inventar- und Ressourcen-Quellcode-Ports. Das ursprünglich bereits vorhandene `UPG_ADJ_INV=2`-Flag an `EclipseMagiciansWorkbenchBlockEntity` hatte aber noch *keine* tatsächlich ausführbare Inventarfunktion. Ebenso war `toggleRecipeLocked` nur intern vorhanden; es gab keinen GUI-Knopf und wiederholtes Craften desselben Items vergaß den Locked-Status.

## Neu in v1.06: Nachbarinventar mit echter Item-Übertragung

- Die originale 48-Slot-Magierwerkbank erhält eine **serverseitig autorisierte** Funktion `importAdjacentItem(Player)`.
- Sie ist ausschließlich mit dem **wirklich gesetzten Upgrade-Bit `UPG_ADJ_INV`** verfügbar. Ein GUI-Button **Pull item** löst die Aktion per normalem `AbstractContainerMenu.clickMenuButton` mit Button-ID 2 aus. Kein frei erfundenes Client-Rezept oder Direktzugriff auf Inventare.
- Prüfung der maximal sechs direkten Nachbarn (oben, unten, Nord, Süd, Ost, West). `level.hasChunkAt` verhindert ein Laden fremder Chunks. Nur tatsächlich vorhandene BlockEntities mit Forge-`IItemHandler` werden angesprochen; mindestens null und höchstens 54 Quellslots pro Nachbar werden geprüft.
- **Ein Item je explizitem Klick**: zuerst `extractItem(index,1,true)`, anschließend überprüft eine vollständige lokale Kopie der 48 Slots mit `insertIntoStorage`, ob das Item wirklich in einen der 27 Lagerplätze passt. Erst danach wird `extractItem(index,1,false)` ausgeführt.
- Ändert ein Modinventar den Ausgabestack zwischen Simulation und tatsächlicher Extraktion, wird der tatsächliche Stack erneut geprüft. Bei unerwartetem Platzmangel wird der entnommene Stack wieder eingefügt oder im Weltblock abgelegt statt ersatzlos gelöscht. Nur ein erfolgreich übertragener Stack wird ins Workbench-NBT übernommen.
- Die Crafting-Matrizen verwenden anschließend wie bisher echte Server-`CraftingRecipe`-Transaktionen. Nutzer können somit Zutaten aus einem Nachbarinventar holen, ins Crafting-Feld legen und tatsächliche Minecraft-Rezepte craften.
- **Keine Behauptung einer vollautomatischen historischen Rezept-Befüllung:** Der Pull ist bewusst eine manuelle, kontrollierbare 1.20.1-Portfunktion; vor allem fremde Lager sollen nicht heimlich leergeräumt werden.

### Fünf neue Forge-GameTests (Quellcode)

`EclipseCP5AdjacentWorkbenchGameTests.java`: Ohne Upgrade keine Extraktion; einzelne Items werden konserviert (1 von 5 transferiert); bei vollem Storage bleibt das Quellinventar unverändert; importierte Rohmaterialien können wirklich zu vier Stöcken verarbeitet werden; Upgrade-Bit und importierte Stacks überstehen NBT Save/Load.

## Neu in v1.07: echte Rezept-Favoriten

- GUI-Button **Lock last** sendet Button-ID 3 an das serverseitige Workbench-Menü. Ohne wirklich gespeichertes Rezept wird die Aktion verweigert.
- `isRecipeLocked(index)` macht den aktuellen Status für Prüfung und Anzeige lesbar, `toggleRecipeLocked(index)` schreibt den gesperrten Zustand auf dem Server.
- `rememberRecipe` übernimmt beim erneuten Herstellen eines bereits bekannten Outputs das `locked`-Flag aus dem bestehenden gespeicherten Datensatz. Das verhindert, dass wiederholtes Craften einen als Favorit markierten Eintrag vergisst.
- Der Locked-Status verbleibt im bekannten `cp5_workbench_recipes`-NBT und ist nach Server-/Chunk-Neuladen vorhanden.

### Vier neue Forge-GameTests (Quellcode)

`EclipseCP5WorkbenchMemoryGameTests.java`: Ohne Rezept keine Sperre, GUI-Klick sperrt reales Crafting-Rezept, wiederholtes Craften erhält die Sperre ohne Rezeptduplikat, World-NBT-Roundtrip und erneutes Entsperren.

## Aktueller CP5-Test- und Release-Status

| Kennzahl | v1.05 | v1.07 |
|---|---:|---:|
| Historische Maschinen im Quellcode registriert | 6/6 | **6/6** |
| Echte Nachbarinventar-Übertragung | nicht vorhanden | **implementiert** |
| Rezept-Sperre aus der GUI | nicht vorhanden | **implementiert** |
| Definierte CP5-Forge-GameTests | 32 | **41** |
| Ausgeführte Forge-GameTests | 0 | **0** |
| Forge-Java17-Compile erfolgreich belegt | nein | **nein** |
| Neue JAR | nein | **nein** |

**Source-Gates:** `test_v106_cp5_workbench_adjacency.py` und `test_v107_cp5_workbench_fidelity.py` verifizieren die Java-Source-Änderungen und exakte Anzahl der angelegten Forge-GameTest-Methoden. Ein Green-Status dieser Python-Checks ersetzt **keinen** Forge-Build oder realen Multiplayer-/Survival-Test.

**Dateien:** `v106_cp5_workbench_adjacent_inventory.py`, `v106b_cp5_workbench_adjacent_gametests.py`, `test_v106_cp5_workbench_adjacency.py`, `v107_cp5_workbench_recipe_lock.py`, `v107b_cp5_workbench_memory_gametests.py`, `test_v107_cp5_workbench_fidelity.py`.

Die GitHub-Workflows `arsmagica-legacy-integration.yml` und `arsmagica-startup-diagnostics.yml` wenden alle Schritte **in genau dieser Reihenfolge nach v1.05** an und behalten ihren ausschließlich manuellen Trigger `workflow_dispatch`; sie verbrauchen keine zusätzlichen automatischen Actions-Minuten.

**CP5 noch nicht vollständig abgeschlossen:** historische Spell-Item-Rezeptzerlegung, Rune-/Keystone-Rechte, originalgetreue 3D-Schubladen-, Magie- und GUI-Animationen, alle Armor-Imbuer-Spezialeffekte, Sonderrezepte und die strenge Forge-/Survival-/Dedicated-Server-/Zwei-Spieler-Abnahme. Die Gesamt-JAR wird wie vereinbart erst zum Projektende erstellt.
