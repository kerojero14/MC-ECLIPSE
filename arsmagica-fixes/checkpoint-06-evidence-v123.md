# 🔮 CP6 – Flicker, Jar, Lure und Habitat – v1.23

**Datum:** 27. Oktober 2026 · **Plattform:** Minecraft 1.20.1 / Forge 47.4.10 / Java 17 · **Mod-ID:** `arsmagicalegacy` · **Codeversion:** `1.5.0-restored.123`

## Historische Referenz

Original-Datei: `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.
Folgende Originalklassen wurden via `javap -c -p` untersucht:

- `am2.entity.EntityFlicker`
- `am2.items.ItemFlickerJar`
- `am2.api.flickers.FlickerGenerationPool`
- `am2.blocks.tileentity.TileEntityFlickerLure`
- `am2.blocks.tileentity.TileEntityFlickerHabitat`
- `am2.blocks.tileentity.flickers.TileEntityFlickerControllerBase`
- `am2.defs.AMRecipes`
- 13 `FlickerOperator*`-Implementierungen

## Tatsächlich in den GitHub-Branch geschriebene Source-Ports

### v1.15 – echte Flicker-Entity und Jar

- `EclipseFlickerEntity` – registrierte AMEntities-Entity mit Attributen, servergesteuerter Bewegung, `SynchedEntityData`-Affinität, NBT-Speicherung und Rechtsklick-Fang durch leeren Jar.
- `EclipseFlickerJarItem` – registriertes Item; leer oder mit genau einer der zehn validierten historischen Affinitäten. Status bleibt in NBT gespeichert; Entity-Fang verbraucht ein echtes leeres Jar und gibt ein echtes gefülltes Jar aus.
- `EclipseFlickerAffinity` – originale Gewichte: Air/Earth/Fire/Water jeweils 50, Arcane/Ice/Lightning/Nature jeweils 25, Ender/Life jeweils 5; Summe 310.
- Registrierungen in `AMEntities`, `AMItems`, `EventHandler`; sichtbarer `EclipseFlickerRenderer` über ClientInit.

### v1.16 – echte Lure-Logik mit Forge-Inventar

- Redstone und 5-%-Spawnversuch pro Tick; **20 Etherium pro erfolgreichem Spawnversuch** (wenn der Spawn nach tatsächlicher Abbuchung scheitert, ist die Power derzeit nicht rückbuchbar).
- Originaler 200-Tick-Rhythmus zum Auffinden von Flickern innerhalb eines Radius von fünf Blöcken.
- Benachbarte North/South/East/West-IItemHandler (maximal 54 Slots, nur geladene Chunks) werden nach tatsächlich entnehmbaren leeren Jars geprüft.
- Simulierte Entnahme, echte Entnahme mit Typ-/Count-/NBT-Vergleich, reale Einlagerung des gefüllten Jars. Bei Inventarkonflikten bleibt das echte Ergebnis als Drop erhalten, statt verloren zu gehen; Entity erst nach Umwandlung entfernt.
- Habitat-ItemHandler nimmt **gefüllte Jars** auf; sechs benachbarte Habitats geben die eingelegten Jar-Affinitäten als Upgrade-Informationen zurück.

### v1.17 – historisches Survival-Rezept und echte Testdefinitionen

- Aus `AMRecipes` rekonstruiertes Shaped-Grid:
  `NWN / G G /  G `, `W=Magic Wall`, `N=Gold Nugget`, `G=Glass Pane`.
- Sieben GameTests definiert für historische Gewichte, leere/volle Jars, ungültige Affinitäten, Entity-NBT, automatische Umwandlung und Schutz vor kostenlosen Jars.

### v1.18–v1.20 – 13 Originalintervalle und Affinitäten

- `EclipseFlickerTiming` mit den historischen `TimeBetweenOperation`-Intervallen. Powered-Basis: `[10,10,200,600,200,300,2000,1,1,100,1,1,2000]`.
- Lightning-Jars reduzieren Item-Transport-, Felled-Oak-, Fishing- und Progeny-Intervalle; bei Progeny mindestens 600 Ticks. Mehrere benachbarte Lightning-Jars werden nicht dedupliziert.
- Redstone hält generelle Habitat-Operatoren an; historisch benötigtes Signal für **Fishing** explizit ausgenommen. Starre Fishing-/Progeny-2000-Tick-Checks wurden zugunsten des Habitat-Schedulers angepasst.
- Fünf GameTests für Intervall- und Upgrade-Regeln, statisches Prüfscript `test_v120_cp6_real_flickers_gate.py`.

### v1.21–v1.23 – Originalgrafiken und spielbare Habitat-GUI

- Originale 1.10.2-PNGs für Flicker (SHA256 `c832b2ce5ecb2b1c66b141bbc791c71da77663fb6f37ff31c219ac00a601596b`) und bereits archivierte **erste Original-Jar-Animationsframes** werden beim Source-Install aus Base64 reproduziert.
- Jar-Itemmodell mit getrennter leerer/voller Darstellung, Client-ItemProperty und NBT-abhängiger Affinitätsfarbe. Die originale Mehrframe-Animation fehlt noch.
- Registriertes `EclipseFlickerHabitatMenu` mit **einem** Forge-`SlotItemHandler` bei Originalposition (79,47), 36 Inventarslots, serverseitiger `stillValid`-Kontrolle und Shift-Transfer.
- `EclipseFlickerHabitatScreen` mit dem originalen GUI-Atlas; leere Hand öffnet die GUI. Sneak+leere Hand entnimmt wie zuvor den Focus/Jar.
- Drei weitere Forge-GameTests zu Menu/Slot/Jar, statisches Prüfsystem `test_v123_cp6_flicker_gui_source_gate.py`.

## Status, Grenzen und Release-Gate

| Kennzahl | Stand |
|---|---|
| 13 Betreiber-IDs / historische Powertabelle | im Source vorhanden |
| Flicker-Entity + Jar + Fang + Lure + Habitat-Integration | neu als echte Java-Source-Ports |
| Habitat Original-GUI | Source-Port vorhanden |
| Neu definierte CP6 Forge-GameTests (v1.10 bis v1.23) | **28** |
| Als tatsächlich ausgeführt bestätigte CP6-GameTests | **0** |
| Aktueller Java17-/Forge-Compile | **nicht bestätigt** |
| Tatsächlich getestete Client-GUI / Server-Restart / Zwei-Spieler-Welt | **nein** |
| JAR gebaut | **nein** |

**Noch nicht originalgetreu vollständig:** Lure-eigener Pufferspeicher (historisch 200) und ChargeRate 5, globales Flicker-Limit von 12 über alle Welten, vollständige Original-AI/-Animationen und Jar-Animationsframes, Operator-Filter/Marker- und Affinitäts-Sonderregeln sowie sämtliche 13 operatorweisen Survival-/Chunk-/Redstone-/Multiplayer-Abnahmen. Der neue Zeitplan-Scheduler entspricht nicht in allen Fällen der alten Power-Ableitungslogik; konkret verwendet er derzeit die powered-Intervalle und prüft eigentliche Etheriumkosten erst beim Ausführen. Das ist **eine überprüfbare Port-Abweichung**, kein als perfekt markierter Originalvertrag.

Beide Forge-Workflows bleiben **ausschließlich manuell (workflow_dispatch)**. Der Jar/Entity/GUI-Source-Code ist committed, aber **CP6 bleibt PARTIAL**, bis ein wirklicher Forge-47.4.10-/Java-17-Build sowie die GameTests und Survival-Abnahme erfolgreich sind.
