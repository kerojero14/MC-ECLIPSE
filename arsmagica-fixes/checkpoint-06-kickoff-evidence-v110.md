# CP6 – Flicker-System begonnen · v1.10

**Datum:** 27. Oktober 2026 · **Zielplattform:** Minecraft 1.20.1 / Forge 47.4.10 / Java 17 · **Mod-ID:** `arsmagicalegacy`.

## Verbindlicher Stand: CP5 NICHT abgeschlossen

Die sechs Maschinen aus CP5 sind als Source-Ports in `arsmagica-fixes/` vorhanden (v0.98–v1.07, 41 definierte CP5-Forge-GameTests). Für CP5 fehlen weiterhin die vollständige historische Spell-Item-Demontage, Rune-/Keystone-Berechtigungen, Spezialfähigkeiten des Armor Imbuers, Calefactor-Sondermechaniken, originale 3D-/GUI-Funktionalität und der echte Java-17-/Forge-/Multiplayer-Test. Kein CP5-DONE oder Release-JAR ohne reale Abnahme.

**Auftrag:** Trotz dieser Restarbeiten CP6 jetzt beginnen, ohne einen automatischen Build auszulösen.

## CP6-Sprint v1.08–v1.10 – echte Änderungen

### 1. Historische Operator-Etheriumkosten v1.08

Quelle: benutzerseitige Original-JAR `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. Abgleich erfolgte direkt über `javap -c -p` für die originalen `am2.blocks.tileentity.flickers.FlickerOperator*`-Klassen, jeweils `PowerPerOperation()`. **Interdiction erbt den Wert von Containment**, deshalb besitzt es keine eigene `PowerPerOperation()`-Methode.

| Mode | Historischer Operator | Original Etherium / Operation | Durch diesen Sprint direkt im Extra-Dispatcher korrigiert? |
|---|---|---:|---|
| 0 | Item Transport | 10 | **Nein** – ältere Habitat-Funktion |
| 1 | Light | 0 | **Nein** – ältere Habitat-Funktion |
| 2 | Interdiction | 5 | **Nein** – ältere Habitat-Funktion |
| 3 | Butchery | 500 | **Ja** |
| 4 | Containment | 5 | **Ja** |
| 5 | Felled Oak | 100 | **Ja** |
| 6 | Fishing | 500 | **Ja** |
| 7 | Flat Lands | 10 | **Ja** |
| 8 | Gentle Rains | 0 | **Ja** |
| 9 | Moonstone Attractor | 10 | **Ja** |
| 10 | Nature's Bounty | 5 | **Ja** |
| 11 | Packed Earth | 10 | **Ja** |
| 12 | Progeny | 500 | **Ja** |

Die vollständige 13-Werte-Tabelle liegt als ausführbare Java-Switchfunktion `EclipseFlickerExtraOperators.originalOperationCost(int)` vor. Die tatsächlichen Etheriumabbuchungen der zehn Zusatzoperatoren benutzen jetzt diese zentrale Funktion. Kostenlosen **Originaloperatoren** (Light/Gentle Rains) darf keine erfundene Gebühr berechnet werden. Die ersten drei Modes müssen in einem weiteren Schritt mit der Habitat-Basisklasse verrechnet werden.

### 2. Historische Progeny-Mechanik

Das Original-`FlickerOperatorProgeny.DoOperation()` erzeugt kein sofortiges Jungtier. Es sucht geeignete erwachsene, nicht verliebte Tiere und ruft **`setInLove(null)`** auf, damit die Vanilla-KI später die Paarung ausführt. Der Port hat zuvor zwei noch nicht verliebte Tiere mit `canMate()` prüfen wollen – diese Bedingung kann gerade deshalb nicht greifen, weil Vanilla bereits verliebte Tiere verlangt.

Neu: alle 2000 Ticks prüfen, mindestens zwei erwachsene und altersgerechte Tiere derselben Klasse in geladenen Chunks im Radius 8, gegen **500 Etherium** beide in Paarungsbereitschaft versetzen. **Kein `spawnChildFromBreeding()` mehr aus dem Operator.** Die originale `SpawnBlacklists.canProgenyAffect`-Blacklist und das genaue Lightning-Upgrade-Timing gehören noch zur CP6-Fidelity-Restarbeit.

### 3. Packed Earth: tatsächlicher Itemverbrauch und sichere Rückgabe

`v109_cp6_packed_earth_transaction.py` ersetzt den bisherigen Patch aus v0.57:

1. Nur bereits geladene Ausgangs- und Zielchunks; höchstens 54 ItemHandler-Quellslots.
2. Nur echte `BlockItem`-Stacks. `extractItem(slot,1,true)` simuliert den möglichen Gegenstand.
3. Vor der Etheriumabbuchung wird `extractItem(slot,1,false)` wirklich ausgeführt und dessen **Identität, NBT und Stückzahl** mit der Simulation verglichen.
4. Zielzustand, vorhandene BlockEntity und Kollisionsbedingungen werden nochmals überprüft; eine ungeeignete Extraktion wird zurückgegeben.
5. Erst jetzt werden **10 Original-Etherium** verbraucht. Wenn nicht genügend Energie verfügbar ist, wird das entnommene Item zurückgegeben.
6. Schlägt die Blockplatzierung fehl, werden wirklich entnommene Items wieder ins Inventar eingefügt oder als tatsächlicher Rest in der Welt gedroppt – keine Gratis-Blockerzeugung.

### 4. Original-GameTests und Source-Gate v1.10

`EclipseCP6OriginalFlickerGameTests.java` definiert fünf zusätzliche **Forge-in-world-Tests**: korrekte 13 Kosten, ungültige Operator-IDs, Gentle-Rains-Bewässerung ohne erfundenen Etheriumverbrauch, Packed Earth ohne echte Blockquelle, kein augenblicklich erzeugtes Progeny-Kalb.

`test_v110_cp6_flicker_source_gate.py` prüft direkt die Klassenquellen, die zehn tatsächlichen Power-Abbuchungsstellen, Progeny-Semantik, BlockItem-Transaktionsabfolge und 5 GameTest-Methoden. Das Script aktualisiert die Quellversion auf **`1.5.0-restored.110`** und schreibt `cp6_v110_source_evidence.json`.

## Offene CP6-Funktionen – keine fälschliche DONE-Markierung

- Originalgetreue Habitat-GUI, echte Filterslots/Foci, Inventar/Operator-Runen, Upgrade-Affinitäten, Redstone-Modi und überprüfte Source-/Destinations-Marker.
- Originalwerte von Item Transport, Light und Interdiction **nicht nur als Kostentabelle**, sondern auch in den drei Basishabitat-Modi.
- Vollständiger Flicker-Lure inklusive echter EntityFlicker-Generierung, PowerNode-Anbindung und Fanglogik sowie tatsächlicher Flicker-Jar mit Affinität.
- Operatorweise Timing-, Mob-/Itemfilter-, Block-Interaktions- und Chunk-/Reload-Tests für sämtliche 13 Operatoren; historische Breed-Blacklist.
- Echte Forge-Java17-Kompilierung, GameTestServer, dedizierter Server, Survival und mindestens zwei Spieler.

## Integration / Build

Die manuellen Workflows `.github/workflows/arsmagica-legacy-integration.yml` und `arsmagica-startup-diagnostics.yml` wenden die Schritte in Reihenfolge **v1.08 → v1.09 → v1.10** nach CP5 v1.07 an. Keine automatischen PR-/Push-Trigger; GitHub-Actions-Limit bleibt geschont. **Keine JAR gebaut, kein Forge-GameTest als grün behauptet.**

Neue Repositorydateien: `v108_cp6_original_flicker_costs_progeny.py`, `v109_cp6_packed_earth_transaction.py`, `v110_cp6_flicker_original_gametests.py`, `test_v110_cp6_flicker_source_gate.py`.
