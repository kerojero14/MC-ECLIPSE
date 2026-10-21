# Ars Magica 2 – Abgleich des Originals mit der Restoration v0.65

**Zielplattform:** Minecraft 1.20.1, Forge 47.4.10, Java 17  
**Mod-ID:** `arsmagicalegacy`, **nicht** `eclipse`  
**Historische Referenz:** [Mithion/ArsMagica2](https://github.com/Mithion/ArsMagica2/tree/master/src/main/java/am2)  
**Port-Grundlage:** [MinecraftschurliMods/Ars-Magica-Legacy (1.20.1)](https://github.com/MinecraftschurliMods/Ars-Magica-Legacy/tree/version/1.20.1)

## Vorab: „Vorhanden“ ist nicht gleich „1:1 originalgetreu“

Der Forge-47.4.10-Build ist eine wichtige Grundlage, aber er ersetzt keinen End-to-End-Survival-/Mehrspieler-Test. Diese Restaurationslinie ist außerdem als **gestapelte PR-Kette** bis v0.65 organisiert; solange sie nicht integriert und getestet ist, darf die alte `main`-Branch nicht als identisch mit dem PR-Stand gelten. Es gibt **keine seriös belegbare Gesamtprozentzahl** für „Originaltreue“ aus Dateianzahl oder Testzahl.

## Aktueller Teststand und CP3-Fortschritt

- **v0.63, bestätigter Lauf:** [57 GameTests erfolgreich, keine Pflichtfehler](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/39639023877), Forge und JAR-Build ebenfalls grün. Der automatische Client-Start-Smoketest ist wegen Timeout-/Exit-0-Konfiguration kein vollwertiger manueller Funktionsbeweis.
- **v0.64, bestätigter Fehlerschritt:** [60 GameTests, 2 Pflichtfehler](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/39655177460): Fire Guardian + 3 Anti-Bypass-Tests bestanden; **Air Guardian** bekam den Item-Drop nicht korrekt an der Hochaltar-Rune und **Ender Guardian** hat sein volles Mehrschicht-Multiblock nicht erkannt.
- **v0.65 Kandidat:** der Air-Guardian-Positivtest legt echte Tarma Roots mit dem produktiven `ItemDropRitualTrigger` am Hochaltar ab, der Ender-Guardian-Test baut das originale 5×5-Kohle-/Gold-Runen-/Black-Aurem-/Feuer-Multiblock in der End-Dimension. **Die Gameplay-Anforderungen bleiben aktiv**. Forge- und GameTest-Nachweis v0.65 noch gesondert erforderlich.

## Was bereits konkret portiert oder ausgebaut wurde (aber teilweise Nachtests benötigt)

| Bereich | Bisheriger Restoration-Kern | Einordnung |
| --- | --- | --- |
| Spell API & Spellbook | 1.20.1-Forge-Port auf Basis Ars Magica Legacy; eigene Korrekturen von Formen und Komponenten | Kern vorhanden, nicht alle historischen Formen/Interaktionen verifiziert |
| Spell Crafting | Altar-Rezepte, Runen und Katalysator-Lebenszyklus in vorherigen CP1-Patches | Umgesetzt in Teilen; umfassender Vollständigkeits-/Survival-Abgleich fehlt |
| Keystone | Persistente Codes, drei reale Runen-Slots, Rune Bag, benannte Presets, Schlossmenü, Portale, Schutz | Echt nutzbarer Kern, weitere historische lockable Blöcke / Cross-Dimension fehlen |
| Flicker | 13 Operatoren in Patchkette registriert, unter anderem Packed Earth mit realem Inventar | Registrierung allein beweist nicht originale Ressourcen-, Filter- und Rückgabesemantik |
| Bosse & Beschwörungen | Guardian-Ritualtests, mehrstufige Bossmechaniken in früheren Checkpoints, Battle Chicken/Hell Cow | Verschiedene funktionale Teile, vollständige Original-KI/Modelle/Balance offen |
| Tests | 57 Pflichtgameplay-Prüfungen v0.63 erfolgreich; v0.64 hat 60 Tests, 2 Pflichtfails | Noch nicht releasezertifiziert |

## Was vom historischen AM2 noch aussteht

### P0 – zuerst funktional sauber machen
1. **Air- und Ender-Guardian-Ritual vollständig grün** mit echten Dimensionen, Richtungs-/Höhenregeln, Vorbedingungen und Negativtests. Fire- und Ice-Guardian-Regressionsschutz beibehalten.
2. **Client- und Server-Starttests härten:** Der aktuelle Client-Probe-Schritt akzeptiert einen Timeout `runClient` mit `exit 0`; daraus folgt kein Beleg für eine erfolgreiche interaktive Sitzung. Explizit Crash-/Registry-/Resources-Prüfung und wirklich gestarteter Client.
3. **Zwei-Client-Multiplayer und reale Survival-Sitzungen:** Kein Free-Rune-/Item-Dupe, Spell-/Altar-Synchronisation, Worldsave/Restart, Portal-Lock-Zugriff, Chunk-Unload, Boss-Rituale und Drop-Rückgabe.
4. **Gestapelte PRs integrieren, JAR eindeutig versionieren, Weltmigration dokumentieren.** Historische Savedata-`keystone_runes`, Portal-`gateway_code` und `gateway_lock_code` müssen auf Updates stabil bleiben.

### P1 – wichtigste fehlende Originalmechaniken
5. **Komplette historische Spell-Crafting-/Altar-Parität.** Kombinationen/Sequenzen aller Originalformen, Mana-/Etheriumverbrauch, Runen/Katalysatoren, Altar-Tier- und Stabilitätsregeln, Inscription-Table-Daten, Abbruch-Rollback, GUIs und multiserverseitiger Fortschritt. Mit echten Rezeptbuch-Vergleichstabellen aus den Originalquellen.
6. **Die 13 Flicker-Operatoren mit originalem Effekt, statt nur Registrierung:** Butchery, Containment, Felled Oak, Fishing, Flat Lands, Gentle Rains, Interdiction, Item Transport, Light, **Moonstone Attractor**, Nature's Bounty, Packed Earth und Progeny. Historische Verteilung/Blacklist/Inventarslots/Filter/Redstone, Flicker Lure/Habitat, Energieverbrauch, Entity Ownership und Chunk-Grenzen. **Moonstone Attractor** ist der Original-Klassenname, nicht Lunar Tides.
7. **Das originale Power-System und die Maschinen:** Obelisken, Celestial Prism, Black Aurem, Mana-Batterien, Essence Conduits/Refiner, Calefactor, Armor Imbuer, Arcane Reconstructor/Deconstructor und deren Block-Entities und GUs; historisches Routing, Flux, Affinities und Multiblock-Updates. Einige Bauteile bestehen im 1.20.1-Port, aber keine vollständige 1:1-Abnahme belegt.
8. **Keystone-System vollständig:** Original-GUI/Scrollbar, verschließbare Keystone Chest, Keystone Door, Spell-Sealed Door, sonstige `IKeystoneLockable`-Varianten, Portalregistrierung, Etherium-Kostenformel und Cross-Dimension-/Recovery-Verhalten. Bestehender v0.61 Editor ist eine funktionale Portierung, keine pixel-/mechanikidentische Altversion.

### P2 – große Original-Erweiterungen und Spezialfälle
9. **Binding, Magie-Waffen und Werkzeuge:** alle historischen Bindings (Bow, Pickaxe, Axe, Shovel, Hoe, Rüstung wo zutreffend), Schadens-/Mana-/Durability- und Zaubereffekte, Inventarwechsel, Entity-/Item-Owner und Tod/Drop-Semantik.
10. **Alle 10 Guardian-Bosse und Beschwörungen:** originale Boss-KI, mehrere echte Spezialangriffe/-phasen, Ritual-/Dimension-/Altarbedingungen, Beute, Modelle/Animationen, Event-/Loot-Sync. Spezialbeschwörungen **Battle Chicken** und **Hell Cow** bleiben bei Ownership, Schaden, Aggro und Loot gegen das Original zu prüfen.
11. **Zauberreise/-interaktion:** Blink, Recall, Transplace, Astral Barrier, Spell Sealed Door, Crystal Marker, Magic Wall und weitere historische Zauber-/Transportdetails mit Cross-Dimension und Server-Sync.
12. **Weitere Originalgeräte/Kreaturen:** Seer Stone, Everstone, Summoner, Inert Spawner, Slipstream Generator, Magician's Workbench, Lectern- und Compendium-Verhalten, Kreaturen-/Loot-/Biome-Details, sofern nicht bereits exakt im Port enthalten. Bestehende Registrierung wird einzeln gegen das Original geprüft.

### P3 – Präsentation, Modpack und finale Freigabe
13. **Originaloberflächen und Assets:** mob-spezifische 3D-Modelle, Animationen, Sounds/Partikeleffekte, Spellbook/Altar/Maschinen-GUIs, echte Rezeptübersichten, Creative-Tab-Auffindbarkeit, Übersetzungen und keine Missing-Textures.
14. **Modpack-/Performance-Stabilität:** Forge 47.4.10, Java 17, ungefähr 40+ andere Mods, Dedicated-Server, Save-Upgrades, Config-Audit und 2+ Spieler über mindestens 60 Minuten mit Bossen, Portalen und Flickern.
15. **Finale JAR erst nach grünem Gameplay-Gate** mit reproduzierbarer Forge-Reobf und benannter Release-Version plus Changelog und Installationsanleitung.

## Was die Roadmap **nicht** verspricht

Die Datei ist **eine überprüfbare Lückenliste, keine Behauptung, dass alles Genannte noch völlig fehlt**. Einige Gegenstände, Maschinen oder Kreaturen existieren bereits teilweise in der Ars-Magica-Legacy-Portbasis. Der offene Punkt ist ihre **originalgetreue Funktion im Survival-Spiel und im Multiplayer**, nicht immer die erstmalige Registrierung. Ergebnisse werden mit nachgewiesenen GameTests aktualisiert.
