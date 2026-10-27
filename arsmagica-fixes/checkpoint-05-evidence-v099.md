# CP5 – Calefactor v0.99: zweite Originalmaschine im Quellcode

**Datum:** 27. Oktober 2026 · **Projekt:** Minecraft 1.20.1, Forge 47.4.10, Java 17 · **Mod-ID:** `arsmagicalegacy` · PR #48.

Original-JAR `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. Die Originalklassendaten wurden direkt per `javap -c -p` untersucht: `am2.blocks.tileentity.TileEntityCalefactor`, `am2.items.ItemFocusCharge`, `am2.defs.AMRecipes`.

## Maschinenstand

| Historisches Gerät | CP5-Status |
|---|---|
| Essence Refiner | v0.98 – SOURCE-IMPLEMENTED: alle 25 historischen Rezepte, neun Slots, Etherium 400 Ticks ×12,5, ursprüngliche Materialien und Core-Herstellung, GUI und 7 Forge-Tests |
| **Calefactor** | **v0.99 – SOURCE-IMPLEMENTED:** Block, BE, Menu, Screen, echte Vanilla-Schmelzrezepte, 9 Slots, Foci, Etherium, Item-NBT, Originalart und 5 Forge-Tests |
| Armor Imbuer | Noch nicht vollständig portiert |
| Arcane Reconstructor | Noch nicht vollständig portiert |
| Arcane Deconstructor | Noch nicht vollständig portiert |
| Magician's Workbench | Noch nicht vollständig portiert |

**Quellcode-Abdeckung CP5:** **2/6 Geräte.** **Laufzeit-Abnahme:** für beide Geräte offen, kein JAR-Build.

## Was neu im CP5-Calefactor-Patch vorhanden ist

- **Blockregistrierung** `arsmagicalegacy:calefactor`, BlockEntity-Type, BlockItem, 9-Slot-Menü und tatsächlich mit Forge ClientInit registrierter Screen, Server-Ticker.
- **Historische Slots:** `0` Input, `1` Output, `2..8` sieben Fokusplätze. Die Fokusplätze akzeptieren im GUI **und über ItemHandler-Automation ausschließlich echte Charge-/Mana-Foci**, keine beliebigen Materialien. Ausgabe kann nicht manuell überschrieben werden; Slot- und Playerinventar sind mit Shift-Klick verbunden.
- **Vanilla-FurnaceRecipes:** Der Server ermittelt Schmelzergebnisse über den tatsächlichen Minecraft-1.20.1-`RecipeManager` und `RecipeType.SMELTING`, statt eigene frei erfundene Schmelztabellen zu verwenden.
- **Historische Kochzeit:** 220 Spielticks ohne Fokus. Jede eingesetzte echte Charge Focus halbiert diese Basiszeit, Minimum 1 Tick.
- **Historischer Strom:** 0,85 Etherium je Tick; Charge Focus multipliziert Kosten je Tick um 2,25, Mana Focus multipliziert je Tick um 0,5. Der Port rechnet in **Milli-Etherium**, nicht grob gerundeten Ganzzahlen, und speichert den Rest über mehrere Rezepte, Fokuswechsel, Chunk-Unload und Neustart. Das Grundschmelzen kostet **187 Etherium je 220-Tick-Rezept**.
- **Sichere Energie:** Serverseitig, nur durch wirklich verknüpfte Energiequellen mit geladenem PowerNode-Pfad. Kein Gratisitem ohne gültiges Smelting-Rezept und abgeschlossene Etherium-/Tick-Abrechnung, kein Fortschritt bei blockiertem Output. Es gibt keine Vanilla-Kohle-Brennstoffsimulation.
- **Original-Rezepte:** Calefactor-Crafting `L L / SRS / SVS` (L: Lapislazuli [Original Farbstoff-Meta 4], S: Stein, R: Redstone, V: Vinteumstaub); Charge Focus `CFC` (C: Glas, F: Standard Focus), direkt aus Original-JAR-`getRecipeItems()`.
- **Original-Assets:** Original Calefactor 64×32 Gesamtatlas (SHA256 `47585b2ae38168333afd0a4645ba464603e8e7e7df80afb64c309fe43aa967a4`), vier verlustfreie 16×16-Ausschnitte (side, top, idle, active) und Charge-Focus-Sprite (SHA256 `2e4c65922386680171844af1a5129c316dba474916bf84fbcebe5bff36e3edbc`) aus der bereitgestellten Original-JAR.
- **Creative-Inventar:** Maschine und Charge Focus erscheinen in den vorhandenen Mod-Tabs.
- **Fünf neue Forge-GameTests:** Rohes Eisen → Eisenbarren nach 220 Ticks mit exakt 187 Etherium, kein kostenloser Output ohne Provider, Fokus-Kosten/Tempo, Fortschritt-/Milli-Etherium-/Source-NBT-Roundtrip, voller/fremder Output verbraucht weder Input noch Strom.
- **Static Gate:** `test_v099_cp5_calefactor.py` kontrolliert Item/BE/Menu/Client-/Texture-Registrierung, Rezepte, historisches Rechenmodell, fünf GameTest-Methoden und die Original-PNG-SHA256s.

## Offene Genauigkeitspunkte

Der historische Calefactor hat über das Standard-Schmelzen hinaus Extras, die noch zu prüfen sind: spezielle Bonus-Ausgaben für Nahrung/Blöcke/Erze, die exakte historische Auslegung von drei verschiedenen PowerTypes bei Sonderfällen, originale GUI-Textur statt modernem Slot-Layout, Original-3D-Renderer/Rotation/Sound und Keystone-Rune-Zugriff. Diese Mechaniken werden **nicht** als fertig behauptet. Ein funktionaler Quellcode ist noch kein erfolgreich kompilierter oder spielgetesteter Calefactor.

### Änderungen im Repository

`arsmagica-fixes/v099_cp5_calefactor_machine.py` – Java-Quellcode und Forge-Registrierungen

`arsmagica-fixes/v099b_cp5_calefactor_textures.py` – Original-PNGs mit SHA256-Gate

`arsmagica-fixes/v099c_cp5_calefactor_gametests.py` – fünf in-world Java GameTests

`arsmagica-fixes/v099d_cp5_calefactor_creative.py` – Creative-Tab-Integration

`arsmagica-fixes/test_v099_cp5_calefactor.py` – Source-Level-Fidelity-Gate

Beide **manuell startbaren** GitHub-Workflows führen diese Scripts **nach** v0.98 und vor den statischen Gesamtprüfungen aus. GitHub-Actions-Push/PR-Trigger bleiben wie gewünscht pausiert. Die JAR wird erst zum Projektabschluss kompiliert.

**Nächster CP5-Batch:** Armor Imbuer mit historisch korrekter Imbue-Infusion, echten Rüstungsattributen, Stage-/Etherium-Daten und GUI; parallel originale Calefactor-Sonderbonus- und GUI-Politur.

## Originalitätsnachweis (zusätzlich verifiziert)

Die beiden Quell-Dateien `arsmagica-fixes/assets/original_block_calefactor_64x32.b64` und `original_focus_machinery_charge.b64` stimmen inklusive abschließendem Zeilenumbruch **bytegenau** mit den direkt aus der Nutzer-JAR erzeugten Base64-Texten überein; geprüft mittels Git-Blob-SHA1. Das dekodierende Texture-Skript prüft zudem die PNG-SHA256s, bevor irgendeine neue Forge-Textur geschrieben wird. Die neuen Java-/Forge-Funktionen sind weiterhin **nicht kompiliert oder im Spiel ausgeführt**.
