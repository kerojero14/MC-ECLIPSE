# Ars Magica Restored — Roadmap bis v0.65 und verbleibende AM2-Originalfunktionen

> **Aktualisierter Original-JAR-Abgleich (AM2 1.10.2, 1.5.1-19) und 16 verbindliche Checkpoints:** [ORIGINAL_AM2_1102_CP_ROADMAP.md](ORIGINAL_AM2_1102_CP_ROADMAP.md). Dieser Abgleich berücksichtigt die tatsächliche Nutzer-JAR und den PR-v0.67-Ausgangsstand (70/70 Pflicht-GameTests bestanden). Die älteren v0.61–v0.65-Befunde unten sind historisch und dürfen nicht als neuester Fehlerstand gelesen werden. CP1 ist ab v0.68 mit einer zweisprachigen Ingame-Zauberanleitung begonnen.


**Plattform:** Minecraft 1.20.1 / Forge 47.4.10 / Java 17 / Mod-ID `arsmagicalegacy`

**Wichtige Einschränkung:** Die neue Restaurationslinie liegt in gestapelten Pull Requests (bis einschließlich v0.61) und nicht komplett in `main`. Forge-Kompilierung ist kein Beweis für uneingeschränkte Spielbarkeit. Abnahme erfordert echte Server-, Client-, Survival- und Multiplayer-Tests.

## Aktueller Keystone-Stand (CP5)

- v0.54: einfache gleichdimensionale Rune-Key-Gateways mit Etherium und Multiblock.
- v0.59: separate persistente Rezeptakel-Schlösser, Inventarschlüssel-Abgleich und Abbauschutz.
- v0.60: GUI mit benannten Original-NBT-Key-Presets (Speichern, Abrufen, Löschen).
- **v0.61:** echte verschiebbare 3 Runen-Items im Keystone-Editor; Rune Bag als Inventar-Container mit gespeicherten Stacks; der Preset-Abruf arrangiert physische Runen mit Duplikationsschutz; getrennte Rezeptakel-Schloss-GUI mit synchronisierten 3 Rune-Indikatoren und serverseitig authentifizierten Lock/Unlock-Aktionen.
- **Noch nicht 1:1 original:** original pixelgenaue GUI-Textur, Rune-Bag-GUI-Layout/Position, Hotkey-/Preset-Liste mit Scrollbar, Keystone-Recovery, alle Blocktypen aus dem historischen `IKeystoneLockable`-Vertrag (Truhen, Türen, Falltüren, Barrieren, Maschinen), Originalportal-Powerrouting und größere Portal-Registry/Cross-Dimension-Unterstützung.

## P0-Befund: ausgeführte GameTests

v0.61, Workflow [39625103668](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/39625103668):
- 56 Tests ausgeführt, **14 Pflicht- und 3 optionale Tests fehlgeschlagen**.
- 10 Original-`SkillLearnRitualTest`-Fälle konstruierten einen Zauber mit `SELF` innerhalb des `SpellStack`, obwohl der aktuelle Spell-Validator `ShapeGroup` + einen mit Component beginnenden `SpellStack` fordert. v0.62 repariert **Testkonstruktion**, ohne die Tests aus dem Lauf auszuschließen. Beide Obelisk-Ritualprüfungen werden analog repariert.
- Neuer `lockMenuRespectsInventoryKeys`-Test: Mockspieler wurde vor der Distanzprüfung nicht explizit zur Position des Rezeptakels bewegt. v0.62 setzt die Testposition und erhält die Zugriffsprüfung.
- Die zwei `purification`/`corruption`-Pflichttests hatten ebenfalls ungültige Spells (`PROJECTILE` im `SpellStack`); v0.62 verschiebt `PROJECTILE` in eine valide `ShapeGroup` und lässt die echten Struktur-/Item- und Zauberprüfungen aktiv. `ice_guardian` erhält v0.62 einen GameTest-eigenen Mock-Spieler statt des globalen gecachten FakePlayers; ob das den Ritualtest repariert, muss der echte Testlauf bestätigen.
- 3 optionale Guardian-Ritualtests sind weiterhin rot. Sie bleiben sichtbar, nicht stillschweigend deaktiviert.

**Sobald v0.62 GameTests laufen, müssen ihre konkreten Ergebnisse erneut ausgewertet werden.** Ein erfolgreicher Forge-Build ist weiterhin keine Survival-/Multiplayer-Freigabe.

## P0 – Aktueller Befund der neu gemessenen Forge-GameTests

Die Diagnose in v0.62, Workflow [39628595266](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/39628595266), reduzierte den Stand **von 14 auf 1 fehlgeschlagenen Pflichttest** (insgesamt 56 GameTests; zehn Skill-Unlocks, zwei Obelisk-Rituale und Keystone-Zugriff nun erfolgreich). Weiterhin **3 optionale Guardian-Tests** rot.

- **Noch rot:** `testIceGuardianSpawnRitual` – Ice Guardian erscheint nicht, obwohl Schneegolem-Aufbau getestet wird.
- **v0.63-Kandidat:** `EntitySummonTrigger` prüft für Schneegolems zusätzlich die exakte Bodenhöhe `entityPos.below()` für das historische Eisen-Runen-Multiblock. Alle bestehenden Struktur- und Kaltbiomprüfungen müssen weiterhin bestehen; keine Boss-Spawns ohne Ring.
- Zusätzlicher negativer GameTest: Schneegolem in kaltem Biom **ohne** Eisen-Runen darf keinen Guardian erzeugen.
- Bei weiterem Fehlschlag zeigt der positive GameTest den Forge-Kaltbiom-Tag und die Patchouli-Multiblockprüfung an drei Höhen.

**Release-Sperre bleibt**, bis sämtliche Pflichttests auf dem tatsächlichen v0.63-Head grün sind und Server-/Client-Smoke-Tests bestanden wurden.

## CP3 v0.64 – Fire / Air / Ender Guardian

**v0.63 validiert:** [Forge-Build](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/39639023665) und [GameTest/Server/Client-Diagnostik](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/39639023877) erfolgreich: **57 GameTests, 0 verpflichtende Fehler, 3 optionale Fehler**.

**v0.64 in Umsetzung:** Historische Ritualvoraussetzungen bleiben vollständig bestehen: Fire Guardian nur in ultrawarmen Dimensionen (Nether) mit Gold-Runen/Obsidian und Wasseressenz, Air Guardian nur ab Y=128 mit Gold-Runenkreis und Tarma Root, Ender Guardian nur im End mit Gold-Runen/Kohle/Black Aurem und Ender Eye.

- Die bisherigen drei optionalen GameTests werden zu **drei verpflichtenden realistischen positiven** Dimension-/Höhen-Tests.
- Drei zusätzliche verpflichtende **Negativtests** prüfen, dass derselbe Boss in falscher Dimension beziehungsweise unter Y=128 *nicht* beschworen werden kann.
- Keine Abschaltung der historischen Biome, Struktur, Dimensions- und Reagenzprüfungen; alle sechs Forge GameTests müssen grün sein.
- Benötigt Forge-Compile + echten GameTest-Nachweis; solange rote Tests auftreten, bleibt Release P0 offen.
- Client-Startup-Workflow ist bisher ein **Diagnostik-Smoke**: `runClient` endet per Timeout und der Schritt verwendet `exit 0`; ein bestandener Workflow allein ist deshalb **keine** vollständig bestätigte manuelle Client- oder Multiplayer-Abnahme.

## Aktueller Stand v0.65

v0.64 GameTest-Diagnose: [Lauf 39655177460](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/39655177460) — **60 GameTests, 2 verpflichtende Fehler** bei Air Guardian und Ender Guardian. Fire Guardian und die drei neuen negativen Dimension-/Höhen-Tests haben bestanden.

In v0.65 wurden der Item-Drop für den Air Guardian am tatsächlichen hohen Runenanker und der vollständige 5×5×2-Ender-Ritualkreis korrigiert. **Diese Version ist noch Kandidat, keine bestätigte Komplettreparatur.**

Der detaillierte Abgleich aller weiterhin offenen **Original-AM2-Systeme und 15 priorisierten Meilensteine** steht in [ORIGINAL_AM2_GAP_AUDIT_v065.md](ORIGINAL_AM2_GAP_AUDIT_v065.md).

## CP1 v0.66 – sieben originale Spell-Crafting-Rezepte

Die frühere CP1-v0.47-Prüfung restaurierte acht originale Rezepte. v0.66 setzt **sieben weitere historische `getRecipeItems()`-Sequenzen** aus den AM2-Originalquellen um: Fire Damage, Frost Damage, Lightning Damage, Light, Haste, Touch und Wall.

- Exakt geordnete Materialstufen; historisches Fish-Meta 0 wird als roher `minecraft:cod` übersetzt. Vinteum- und Topaz-OreDict-Metadaten verwenden gleichwertige Forge-Tags.
- Wall benötigt erneut **zwei Magic-Wall-Blöcke** plus das originale **2500 Etherium beliebigen Typs**.
- Die bestehenden Mana-/Affinity-Daten und Zaubereffekte werden nicht verändert.
- **Sieben neue Forge-GameTests prüfen die über DataManager tatsächlich geladenen Rezeptdaten**, nicht nur Textdateien. CI- und Survival-Bestätigung der v0.66 bleiben ein Release-Gate.
- Original-`Beam` bleibt für spätere Wiederherstellung vorgemerkt: dessen altes `standardFocus` benötigt eine saubere existierende 1.20.1-Item-Entsprechung und darf nicht durch ein erfundenes Item ersetzt werden.
- Weitere der historischen 121 Spell-Part-Datensätze müssen noch einzeln mit dem Original abgeglichen werden; 15 verglichene Rezepte sind nicht gleichbedeutend mit vollständigem Crafting-Original.

## CP1 v0.67 – Altar-Fortschritt und Oculus-Freischaltung

Die vorherige v0.66-Forge-Kompilierung und JAR-Verifizierung waren erfolgreich, doch der GameTest-Lauf [39668186338](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/39668186338) meldete unter 67 Tests **einen Pflichtfehler beim Water Guardian**, nicht bei den sieben neuen Rezepttests. Die v0.67 korrigiert deshalb ergänzend die Testumgebung: Beide echten Zutaten (Eichenboot + Wassereimer) werden auf derselben originalen Redstone-Runenstruktur im Ozeanbiom abgelegt und über den produktiven Forge-PlayerTick-Ritualauslöser geprüft. Der echte Testlauf muss diesen Fix bestätigen.

- **Altar-Fehler:** Der vorhandene `consumeTick()`-Pfad synchronisierte und speicherte teils nur eine *zurückgegebene Rest-Zutat*. War eine Zutat oder Etherium-Stufe genau vollständig verbraucht, konnte ein Rezeptschritt entfernt werden, ohne den BlockEntity-Speicherzustand als verändert zu kennzeichnen. v0.67 erfasst die Rezept-Queue vor und nach dem Tick und persistiert/synchronisiert **jede echte Änderung**, auch vollständige Entfernung, Abbruch, Buchstatus, Start-Rune und Power-Anforderung. Keine kostenlosen Zutaten und keine Erleichterung der Altarbedingungen.
- **Drei zusätzliche Forge GameTests** prüfen echte ItemEntity-Zutaten: gestückelter Mengenverbrauch über mehrere Stacks, Ablehnung falscher Zutaten, kein Überverbrauch.
- **Oculus-Hinweis:** Der historische Gate bleibt. Standardmäßig `require_compendium_crafting = true`. Ohne Crafting-Event und magisches Level >0 sagt die alte Version nur „Magical forces prevent ...“; v0.67 erklärt zusätzlich, dass das Arcane Compendium **selbst im Crafting Table hergestellt** werden muss. Creative/Spectator oder Deaktivieren der Config erlauben Zugang, wie bereits im Basisport.
- **Noch offen:** Interaktive Reload-/Server-Neustart-Tests, 1:1 historische Altarstruktur und Etherium-Netzwerk/Power-Verteilung; Water-Guardian-GameTest bleibt Release-Gate, bis der korrigierte Zwei-Zutaten-Ritualtest tatsächlich besteht.

## Prioritäten / Fertigstellung

| Priorität | Ziel / nächster Checkpoint | Konkrete offene Implementierungen | Erforderliche Abnahme |
| --- | --- | --- | --- |
| **P0** | **Stabilität und Release-Gate** | nach v0.63 vollständig grüne Skill-, Keystone- und Ice-Guardian-Tests behalten; die beiden v0.64-Pflichtfehler Air und Ender mit v0.65 abstellen; Forge-Client und dedizierter Server starten; Version-Reihung und `main` Integration | alle erforderlichen Tests grün; JAR reproduzierbar; Server und 2 Spieler 60+ Minuten ohne Crash/Dupes |
| **P1** | **Keystone-Originalparität** | Historische drei Slotpositionen/Original-GUI, Preset-Scrollbar, vollständiges Rune-Bag-Handling bei vollem Inventar/Disconnect; Key-Recovery, IKeystoneLockable für Türen/Truhen/Barrieren/Maschinen; klassische Portalstruktur-Varianten, Standort-Registry und Dimensionen | 2 Spieler testen Schlosszugriff, Bag-Inventar, Pick-up, Reload, Portal-Routing und Sicherheitsfälle |
| **P1** | **Spell Crafting und Altäre (CP1)** | lückenlose originale Rezeptmatrix, Altar-Essences/Katalysatoren, Form/Reihenfolge, Altar-Fortschritt-Sync, Fehler- und Inventarrollback, 1:1 GUI | automatisierte Crafting-GameTests und Survival-Zauber von Rezept bis Wirkung |
| **P1** | **13 Flicker-Operatoren (CP4)** | jede Originalfunktion mit Energie-, Affinitäts-, Inventar-, Redstone- und Blockfilterregeln; Item-Transport, Light, Interdiction, Butchery, Containment, Felled Oak, Fishing, Flat Lands, Gentle Rains, Moonstone Attractor, Nature's Bounty, Packed Earth, Progeny | 13 maschinennahe Tests inkl. Chunk-Unload und Antidupe |
| **P2** | **Binding und gebundene Items (CP2)** | Original-Katalysatoren, Inventarzustand, Angriff/Zauber/Tod/Drop, Hoe/Bow/Pickaxe/Axe/Shovel parity, MP-Sync | Tool-GameTests, PvE und Server-Reconnect |
| **P2** | **Beschwörungen und Bosse (CP3)** | Battle Chicken, Hell Cow, Phylactery-Binding, Besitzerlogik und Spezial-KI, Original-Loot, Modelle/Texturen, 10 Guardian-Spezialphasen und Rituale | Boss-Ritual-Tests, Spawn-Survival, Gruppen-/PvP-Faction-Sicherheit |
| **P2** | **Teleport-Zauber (CP5)** | Blink, Recall, Transplace mit serverseitig synchronen Zielmarkern, Cross-Dimension und Cooldown, sichere Landezonen | 2 Dimensionen, 2 Spieler, Restart und Weltwechsel |
| **P3** | **Originalpräsentation und Politur** | originale GUI-/Boss-/Mob-Modelle, Animationen, Effekte, Sounds, deutsch/englische Texte, vollständiges Creative-Tab und Rezeptbuch | Client-FPS, GUI-Screenshots, Assets ohne Missing-Texture |
| **P3** | **Modpack-Release** | Kompatibilität mit 40+ Forge-Mods, Config-/Performance-Audits, Server-Backup, Migrationshinweise, Benutzer-Dokumentation | reproduzierbares Release-Build, Installations-/Upgrade-Tests |

### Release-Regeln

1. **Kein `fertig`, bis der jeweilige Code echte Forge- und GameTest-Läufe bestanden hat.** Ein PR oder ein grün gebautes JAR ist nur eine Kandidatenversion.
2. Jeder Mechanik-PR braucht historische Quellenreferenz, positive und negative Regressionstests sowie Mehrspieler-/Survival-Abnahmekriterien.
3. Keine kaputten Rune-Bag-/Keystone-Welten nach Updates: existierendes `arsmagicalegacy:keystone_runes`, `gateway_code` und `gateway_lock_code` bleiben kompatibel.
4. Priorität zuerst P0-Build/Tests, dann Keystone-Restparität, danach Spell Crafting und Flicker, anschließend Spezialmechaniken und Optik.
