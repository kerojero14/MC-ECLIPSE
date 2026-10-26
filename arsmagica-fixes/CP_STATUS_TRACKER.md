# Ars Magica Restored – CP-Abnahme-Tracker (Original 1.10.2 → Forge 1.20.1)

**Originalreferenz:** Benutzer-JAR `ArsMagica2-1.10.2-1.5.1-19.jar`; SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. **Basis:** PR #35 / v0.68 auf PR #34 / v0.67. **Ziel:** Forge 47.4.10, Java 17, Mod-ID `arsmagicalegacy`.

**Statusbegriffe:** `DONE` bedeutet nachweislich vollständige Original-Semantik **und** GameTests **und** Survival/2-Spieler-Abnahme. `PARTIAL` bedeutet lauffähige Teilimplementierungen oder unvollständig validierte Mechaniken. `MISSING` bedeutet ein komplettes Kernsystem fehlt. `AUDIT` bedeutet Unterschiede werden zuerst erhoben. Die Prozentzahlen sind *Schätzungen*, keine Dateistatistik.

| CP | System | Status | Nachgewiesene Basis | Konkreter nächster Abschlussnachweis |
|---|---|---|---|---|
| CP0 | Original-JAR-Audit, Checkpoint-Basis | **PARTIAL** | 3236 JAR-Einträge, 1074 Klassen, 1047 Bilder, 110 OGG, 79 Komponenten, 19 Formklassen, 21 Modifierklassen, 32 Abilityklassen; Originalmatrix im `ORIGINAL_AM2_1102_CP_ROADMAP.md` | konkrete *jede* Originalklasse ↔ Portfunktion/Registry/Disposition; messbare `done/partial/missing` Zählung |
| CP1 | Ersten Zauber tatsächlich craften | **PARTIAL** | v0.67 Altar-Reparaturen; v0.68 zweisprachiger Patchouli-Guide `mechanics/first_spell`; Spell-Engine + Inscription/Altar; v0.70 Inscription-Table-Rezeptausgabe bei normalem und Shift-Klick sowie GUI-Sync (PR #38, Build offen); v0.71 Oculus-/Inschriftentisch-Freischaltung bei vorhandenem Compendium, serverseitige Erst-Level-Reparatur, 4 Forge-GameTests (Build offen); v0.72 dedizierter Server: Lectern-Seiten ohne ClientPlayer und Rezeptvalidierung; v0.72b Original-Inscription-Finalisierung und Reset; 7 Forge-Spell-Pipeline-GameTests (Build offen) | Survival Oculus, Buch-und-Feder-Rezept, Altar, Item-Einwurf, Ausgabe und Cast; Player-Reload + zweiten Client testen |
| CP2 | 79 Spell-Komponenten, 19 Formen, 21 Modifikatoren | **PARTIAL** | 1.20.1 Spell-Part Registry und v0.37–45 Fixes; v0.71 Original-JAR-Inventar aller 119 Klassen und automatischer JSON-Rezept-Lückenbericht (keine Funktionsabnahme); v0.73 **originaler Mark-Zauber** mit roter Rune/Karte, persistenter Spieler-Markierung und Recall-Anbindung, RandomTeleport-Reichweite/Forge-Event/Sicherheitsprüfung; 5 neue GameTests (Build offen); v0.74 originalgetreue 600-Tick-Leap-/Chrono-Buff-Laufzeit und 70/80-Mana, Leap-Rezept, Temporal-Anchor-Reload/Teleport-Schutz, Magic-Shield-Fix, +7 GameTests sowie 119-teilige Semantikmatrix, originale Leap-Sanduhr-Ritualverstärkung und ChronoAnchor-Rezeptfolge (Build offen); v0.75 registrierte und quelltextseitig implementierte ManaLink/Accelerate/Freeze/ManaShield/Appropriation/Toggle plus Radius/Speed, Originalzutaten als gesperrte Item-Tags, Oculus-Skills/Icons, 7 zusätzliche Forge-GameTests (Build offen) | **Noch kein CP2-Abschluss**: v0.75 Forge-Kompilierung/7 neue GameTests, Survival- und zwei echte Spieler; Originalrezepte der Spezialgeräte Mana Battery/Conduit/Mana Focus, Modifikator-Rezepte und 119 individuelle Positiv-/Negativ-Wirkungstests. Binding im v0.36-Overlay; Toggle bislang Source und Tests statt bestätigter Live-Abnahme. |
| CP3 | Vollständiger Altar, Reagenzien & Recipes | **PARTIAL** | 15 historische Rezeptsequenzen individuell umgesetzt (8 v0.47, 7 v0.66); Fortschritt/Persistenz v0.67; v0.71 deterministischer Soll/Ist-Rezeptressourcen-Audit für 79+19+21 Originalklassen; v0.77b Ice-Guardian-Forge-GameTest-Fix (echter Ring/Biom-Tag, kein Gameplay-Bypass); v0.78 zehn weitere Original-JAR-getRecipe-Sequenzen mit zehn In-World Forge-GameTests (Knockback, RandomTeleport, Levitation, LifeTap, Harvest, Ignition, Drought, Telekinesis, Attract, Repel); v0.77d drei zusätzliche In-World-GameTests für Etherium-Bindung und NBT; v0.77 weitere 9 Original-JAR-getRecipe-Sequenzen (Slowfall, Regeneration, Shield, Blink, Dig, CreateWater, Fling, GravityWell, PlaceBlock), dazu 9 neue Forge-Rezept-GameTests und Ursprungs-SHA-Beleg; echter Runtime-Run noch offen | übrige Originalrezepte + je Stufe richtige Reihenfolge/Etherium/Struktur/Reload/Failsafe |
| CP4 | Historische Etherium Power Nodes | **MISSING** | Obelisk/Black Aurem/Celestial Prism und Ersatz-Etherium-API | PowerNodeRegistry, Conduit, Mana Battery, Pathfinder, Transfer, Save/Reload, Leistungs- und Chunktests |
| CP5 | Die sechs Maschinen | **MISSING** | keine sechs gleichwertig registrierten 1.20.1-Maschinen nachgewiesen | Calefactor, Essence Refiner, Armor Imbuer, Reconstructor, Deconstructor, Magician's Workbench inkl. GUIs |
| CP6 | 13 Flicker + Habitat, Lure, Jar | **PARTIAL** | v0.39/55/57 Operator-Logik vorhanden | originale Filterslots, Etherium, Itemregeln, GUI, Redstone, Lure/Jar, Inventar, Ent-/Beladen, Chunk-Sicherheit |
| CP7 | Keystone-Portal + Sicherungsblöcke | **PARTIAL** | v0.54/59/60/61: Portal, Schlüssel-Presets, physische Runen, Rune Bag, Rezeptakel | Chest, Door, Trapdoor, Spell-Sealed Door, Cross-Dimension, Original-Registrierung und Permissions |
| CP8 | Binding, Tools, Staff, Shield, Foci | **PARTIAL** | v0.40–53/58: mehrere Bound Tools, Phylactery, Special Summons | Bound Shield/Hoe/Bow vollständig; Spell Staff, Focus-Typen, NBT, PVP, Death/Reconnect |
| CP9 | 10 Bosskämpfe & 30 historische AI-Klassen | **PARTIAL** | 10 registrierte Guardian-Entities; v0.44 & v0.63–65 Spezial-/Ritualfixes | 30 AI-Klassen semantisch abgeglichen, Spezialphasen, Loot, Live-Kampf und Multiplayer |
| CP10 | Originalmobs & Sonderbeschwörungen | **PARTIAL** | Dryad, Mage, Mana Creeper, Battle Chicken, Hell Cow und weitere | Elementals, Hecate, Darkling, Flicker, Rift Storage, Chest Golem/Broom, Spawn/AI/Modelle |
| CP11 | 32 Affinitäts-Abilities, Rüstungsinfusion | **PARTIAL** | Affinitäts-/Fähigkeiten-Registries und Buff-Engine | alle 32 Funktionspfade testen; Armor Imbuement fehlt als volles Maschinensystem |
| CP12 | Fluggerät, Reise-/Utilitygeräte | **MISSING** | vereinzelte Utility-Annäherungen (v0.39 Broom **nicht** reitbar) | echtes Air Sled, Broom, Slipstream, Marker, Seer Stone, Everstone, Dimensionstransfer |
| CP13 | Weltgenerierung, Witchwood, Journal | **PARTIAL** | Ore/Meteor/Witchwood-/Blumen-Bestandteile 1.20.1 vorhanden | Witchwood-Biom, Spawnraten, Journal-Verfügbarkeit, Survival-Progression, Loot |
| CP14 | 1:1 GUI, Sound, Animationen, Modelle | **PARTIAL** | moderne Boss-Geoassets, Patchouli-Buch, GUI-Basis | alte Assets/rechtlich zulässige Nachbildung, HUD, original Mechanik-GUIs, 110 OGG semantisch vergleichen |
| CP15 | Multiplayer, JEI, Release, Migration | **MISSING** | v0.67 70/70 Pflicht-GameTests, Forge-Reobf, Server-Startup bestanden | manueller echter Client, zwei Spieler >60 min, world-save, JEI, Rückwärtskompatibilität, Release-JAR |

## Fortschritt

- **Klar offene Kern-CPs:** CP4, CP5, CP12, CP15.
- **Teilweise / noch nicht vollständig abgenommen:** CP0–3, CP6–11, CP13–14.
- **Vollständig originalgetreu und spielerisch abgenommen:** aktuell **0 von 16 Checkpoints** – nicht zu verwechseln mit „0 Funktionen implementiert“.
- **Breite Gameplay-Abdeckung (vorläufig):** **45–65 %, Mittelpunkt etwa 55 %**. Dieser Schätzwert ist kein arithmetischer CP-Durchschnitt und kann erst durch die Matrix aller Originalmechaniken ersetzt werden.
- **Technischer Erfolgsnachweis:** v0.67 [70/70 Pflicht-GameTests](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/39673357766). `runClient`-Smoke mit `exit 0` kann fehlgeschlagene GUI-/Client-Starts verdecken; ersetzt keinen echten Clienttest.

## Nächste konkrete Reihenfolge (Weaponcases-Prinzip)

1. **CP1**: Spielstart → erster echter Spell im Survival. Bei blocker: konkreten Java-/GUI-/Altarfehler reparieren, nicht nur Wiki-Text.
2. **CP3**: restliche historische Komponentenrezepte; Prüfung der Etherium-/Stabilitäts- und Verbrauchsbedingungen.
3. **CP4**: PowerNode + Conduits + Mana Battery als funktionierendes Energiesystem.
4. **CP5**: Maschinen einzeln implementieren und jeweils erst nach echtem GUI-/Inventar-/Rezepttest abhaken.
5. **CP2/6/7**: Mark+Recall und RandomTeleport eingeführt (v0.73), als Nächstes Leap/Temporal Anchor und ManaLink erst nach CP4; übrige Spell-Part-Tests, Flicker, Keystone auf 1:1 Originalvertrag.
6. **CP8–14**: Equipment, Bosse/Kreaturen, Affinitäten, Transport, Weltgenerierung und 1:1-GUIs.
7. **CP15**: JEI, Server, 2-Spieler-Test, Migration und erst dann offizieller Release.

**Release-Gate:** Jeder CP braucht eigene `checkpoint-NN-evidence.md` mit Original-Referenzen, Registrierungen, positiven/negativen Forge-GameTests, GitHub-Run, Survival-Gegenprobe, Restlücken. Keine Dummy-Registries, Null-Mechaniken oder unprüfbare Prozentbehauptungen.
