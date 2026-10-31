# Ars Magica Legacy – CP4 Quellcode-Audit v0.89

**Datum:** 26.10.2026 · **Minecraft:** 1.20.1 / Forge 47.4.10 / Java 17 · **Mod-ID:** `arsmagicalegacy` · **Pull Request:** #48.

**Aktuelle Arbeitsweise:** Quellcode fortentwickeln; **keine** neue JAR, kein Forge-Build und keine GameTest-Abnahme bis zum gemeinsamen finalen Release. GitHub Actions ist wegen ausgeschöpftem Kontingent blockiert. Die Build-/GameTest-Kommandos sind für später in beiden Workflows und im lokalen Codespaces-Runner eingetragen.

## CP4 – tatsächlich hinzugefügte Mechaniken

### v0.82–v0.86 (vorhanden)

- 250.000-Etherium-Mana-Batterie, Original-Crafting/Reagenzien, Redstone-Ladefreigabe und NBT.
- Original-Essence-Conduit-Block als Relais ohne eigene Etherium-Produktion.
- Crystal-Wrench-Bindung, Redstone-Prüfung, power graph / Graph-Suche.
- Originalgrafiken und Loot.
- Generatoren Black Aurem und Celestial Prism persistieren tatsächlichen Energiegewinn/-verbrauch; Obelisk und SimpleEtheriumProvider gegen negative/überlaufende Etheriumwerte gehärtet.

### v0.87 – Energie- und Verbindungsintegrität

`arsmagica-fixes/v087_cp4_power_integrity.py`

1. **Echte Gesamtladungsgrenze:** Alle per Crystal Wrench gebundenen Generatoren teilen sich zusammen **1.000 Etherium je Batterie-Anfrage**. Früher galt der Grenzwert versehentlich pro Etherium-Typ. Eine Battery darf nicht mehrere Typen gleichzeitig aufnehmen.
2. **Serverseitige Autorisierung:** Eine Energieentnahme über die Batterie-Capability erfordert einen geladenen Empfänger und einen tatsächlich aktiven Funk-/Conduit-Pfad. Aus leeren, entfernten oder nicht verbundenen Netzen darf nichts gezogen werden.
3. **NTB-Härtung:** Ungültig gespeicherte Mehrfach-Etherium-Typen werden beim Laden auf die erlaubte Original-Einzeltype reduziert. Negative Werte und Kapazitätsüberläufe werden nicht übernommen.
4. **Bindungs-Limit:** Maximal 128 einzelne Quellen, nur bis 32 Blöcke Wrench-Reichweite; gespeicherte Links werden beim erneutem Binden ausgeschaltet.
5. **Crystal Wrench:** Gespeicherte Quelle enthält die **Dimension**. Alte Positions-NBT ohne Dimension muss neu ausgewählt werden; manipulierte Positions-NBT darf den Server nicht abstürzen lassen.
6. **Forge-Lebenszyklus:** Batterie-Capabilities werden beim Chunk-Unload invalidiert und beim Wiederaufleben aktualisiert.

**GameTests:** 6 neue echte Forge-GameTests mit echten Obelisken und Batterien: gemeinsames Entnahmebudget, ungültiges Ziel, fehlerhaftes Mehrtyp-NBT, Wechsel nach vollständiger Entleerung, Fernentnahme ohne Funkroute, An-/Abwahl von Quellen.

### v0.88 – performante Conduit-Graph-Suche + Status

`arsmagica-fixes/v088_cp4_relay_and_status.py`

1. **Schnellere Suche:** Statt bei jedem Relay 21×21×21 BlockStates abzufragen, untersucht der Pathfinder ausschließlich vorhandene BlockEntity-Positionen in **bereits geladenen** Nachbarchunks. Kein `getChunk` mit `create=true`, keine Terrain-Generierung.
2. **Schutz vor Lag:** Suchgrenze 96 Relais, 8 Relais-Sprünge und höchstens 8.192 untersuchte BlockEntities pro Suche. Überschreitung bedeutet *keine* Energieverbindung, niemals Energie-Erzeugung.
3. **Redstone-Schalter:** Ein Essence Conduit unter Redstone-Spannung relayt nicht; Abschalten/Lösen ändert keine gespeicherten Wrench-Links.
4. **Interaktion im Spiel:** Leere-Hand-Rechtsklick Batterie = Ladezustand, Typ, Quellenzahl und Redstone-Status in der Actionbar; Conduit = Relaisstatus/Reichweite. Andere Items einschließlich Crystal Wrench werden durchgelassen.
5. **DE/EN-Lokalisierung.**

**GameTests:** 2 neue Tests: Redstone-Abschaltung eines wirklichen Relais und Direktrouting unter 10 Blöcken ohne Relais.

### v0.89 – der Altar gehört jetzt zum selben Netz

`arsmagica-fixes/v089_cp4_altar_power_graph.py`

1. **Crafting Altar nutzt den identischen Funkgraphen** wie Mana Battery. Ein gebundener Obelisk in 32 Blöcken Entfernung ohne aktiven <=10-Blöcke-Funkpfad kann nicht mehr fälschlicherweise Etherium liefern. Essence Conduits können die Zwischenstrecken überbrücken.
2. **Persistenz bleibt:** Temporär ungeladene Generatoren oder Redstone-abgeschaltete Conduits entfernen *nicht* automatisch die gespeicherte Altar-Verknüpfung. Dauerhaft zerstörte und geladene Generatoren werden weiterhin durch bestehende CP3-Prüfungen entfernt.
3. **Berechtigte Verknüpfung:** Serverseitig, höchstens 32 Blöcke direkt von der ausgewählten Quelle, maximal 128 Quellen, keine Selbstbindung.
4. **Capabilities:** Altar-Consumer wird bei Entfernen/Chunk-Unload invalidiert und bei Wiederanmeldung neu angeboten.

**GameTests:** 3 neue Forge-Tests: Obelisk-Bindung und Unbind, Entfernung eines Generators, invalidierte und wiederhergestellte Altar-Capability.

## Forge-GameTests: definierter Umfang, nicht Ausführung

| Änderung | Zusätzliche GameTests |
|---|---:|
| CP4 v0.82 | 4 |
| CP4 v0.85 | 4 |
| CP4 v0.86 | 2 |
| CP4 v0.87 | 6 |
| CP4 v0.88 | 2 |
| CP4 v0.89 | 3 |
| **Gesamt** | **21** |

Die Tests sind als Java-Quellcode im Overlay vorhanden und werden von beiden Workflows für den letzten Build installiert. **Keiner dieser 21 neuen Forge-Tests ist als erfolgreich ausgeführt belegt**; bestehende ältere Tests wurden nicht erneut gefahren. Buildzustand/Spielbarkeit dürfen daraus nicht abgeleitet werden.

## Späterer Survival-Nutzungsablauf (nach erfolgreichem Build)

1. Obelisk mit echtem Brennstoff aufladen.
2. Essence Conduits im Abstand von maximal 10 Blöcken platzieren, wenn Quelle und Batterie/Altar zu weit entfernt sind. Ein rotes Redstone-Signal deaktiviert das jeweilige Relais.
3. Crystal Wrench: Schleichen + Rechtsklick auf den Generator, danach Rechtsklick auf die Mana Battery. Redstone-Signal an der Batterie aktiviert ihre 1.000-Etherium-Anforderung alle 20 Ticks.
4. Crystal Wrench: Schleichen + Rechtsklick auf die Batterie, danach Rechtsklick auf den Crafting Altar. Der Altar kann dann gemäß seinem Spell-Rezept Etherium von der Batterie beziehen, solange ein aktiver Funkpfad existiert.
5. Batterie/Conduit mit leerer Hand anklicken, um Status zu lesen. Test mit ausgefallenem/reaktiviertem Relais sowie getrennten Server-JVM-Neustarts wiederholen.

## CP4 – weiterhin offen vor echter Fertigstellung

- Historisches vollständiges PowerNodeRegistry-System einschließlich Prioritäten, dynamischem Netzwerk-Handling, Sonderknoten und Detail-Automation.
- Endgültige Originaltreue der Batterie-/Conduit-Animationen bzw. TESR und UI.
- Benchmarks mit vielen Batterien/Conduits sowie Chunkgrenzen und zwei echten Spielern.
- Reale Survival-Abnahme und Forge-47.4.10-Kompilierung; eventuelle API-Konflikte nach Rückkehr des Buildzugangs beheben.
- Eventuelle Herkunft/Herstellung noch fehlender Spezialmaterialien über die nachfolgenden Checkpoints.

**Status: CP4 PARTIAL – mehrere echte Quellcode-Funktionen implementiert, aber absichtlich noch keine neue JAR erzeugt und keine grüne Forge-Abnahme behauptet.**
