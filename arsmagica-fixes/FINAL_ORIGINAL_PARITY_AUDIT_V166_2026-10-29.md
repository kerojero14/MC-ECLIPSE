# Finale Bestandsaufnahme: Original Ars Magica 2 (1.10.2) vs. Restoration 1.20.1 v1.66
**Auditdatum:** 29. Oktober 2026 | **Mod-ID:** `arsmagicalegacy` | Forge 47.4.10, Java 17
**Zweck:** verbindliche Grundlage für die **anschließende letzte Roadmap**, ausdrücklich **keine neue Implementierung**.

## Evidenzbasis und Grenzen
- Historisches Benutzer-Original: `ArsMagica2-1.10.2-1.5.1-19.jar`, dokumentierter SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.
- Frühere JAR-Auswertung: `ORIGINAL_AM2_1102_CP_ROADMAP.md` und `CP_STATUS_TRACKER.md`; Original-1.7.x-Quellen des öffentlichen `Mithion/ArsMagica2` nur als ergänzender historischer Vergleich.
- Aktuell im Audit konkret gelesene Quellen: CP0–CP15-Tracker, Original-Audit, v1.66 CP8-Abschlussbericht und Einzelpatches, 1.20.1-Upstream `AMItems.java` und `build.gradle.kts`, beide GitHub-Workflows.
- **Original-JAR selbst lag in diesem Auditlauf nicht erneut als binär lesbare Datei vor**; Inventarzahlen stammen aus dem vorherigen dokumentierten ZIP-Audit, nicht einer frischen Durchzählung. Es gibt auch **keinen aktuellen Build, Test, Survival-Durchlauf oder vollständigen Klassen-für-Klassen-Abgleich**, der eine exakte Prozentzahl rechtfertigt.
- Statuslegende: **KERN VORHANDEN** heißt echter Port-/Patch-Quellcode; **PARTIAL** bedeutet teils implementiert/ungeprüft; **FEHLT/UNBELEGT** bedeutet konkrete Kernmechanik nicht vollwertig nachgewiesen. **SOURCE** heißt ausdrücklich **nicht** runtime-verifiziert.

## Gemessene Original-JAR-Größen (früherer ZIP-Audit)
- 3.236 ZIP-Einträge, 1.074 .class (1.064 `am2`), 950 ursprüngliche Top-Level-Klassen.
- 1.047 PNGs, 110 OGG, 33 GUI-Klassen, 27 Container-Klassen.
- 79 Komponenten, 19 Shape-Klassen (inklusive MissingShape), 21 Modifierklassen (inklusive MissingModifier), 13 Flicker-Operatoren, 32 Affinitäts-Abilityklassen, 30 Boss-AI-Klassen, 17 Armor-Infusionsklassen inklusive Hilfen.
- Klassenzahlen und PNGs sind keine Funktionsabdeckung.

## CP0–CP15 Vergleich: Originalanforderung / was wirklich in SOURCE vorhanden ist / Rest

| CP | Funktion | Vorhandene Implementierung | Offene Originalparität / Abnahme | Befund |
|----|-----------|----------------------------|---------------------------------|--------|
| CP0 | JAR-Inventar, reproduzierbare Baseline | Original-JAR-Metadaten und Klassenfamilien dokumentiert, viele JSON-Rezeptmatrizen | Keine lückenlose 950-Klassen-zu-Port-Matrix mit runtime-Nachweisen; Original-JAR heute nicht frisch binär geöffnet | PARTIAL |
| CP1 | Arcane Compendium → Oculus → Inscription Table → Altar → Cast | Spell-Engine, Freischaltungs-/Rechtsklick- und Spell-Rezept-Workarounds, GUI/NBT-Patches, Einstiegsguide | Ein vollständiger frischer Survival-Erstzauber, Altar-Craft/Reload, 2-Spieler-Spiel nicht nachgewiesen | SOURCE/PARTIAL |
| CP2 | 79 Komponenten, 19 Formen, 21 Modifier, Mana/Burnout | Registrierungen und zahlreiche echte Spezialkomponenten, Binding-, Mark-/Leap-/Chrono-/ManaLink-/Toggle-Fixes; 119-teilige Matrix | Alle 119 Klassen **semantisch** mit positiven/negativen Kombinationen, PvP, Kosten, Save/Reload verifizieren | SOURCE/PARTIAL |
| CP3 | Alle Spell-Crafting-Reagenzien/Altartiers | Im Tracker v0.84: 116/116 historische Rezeptarrays zugeordnet, 115/116 physische Identität plus unmöglicher historischer Endportal-Sonderfall; Etherium-/Altar-/NBT-Patches | Echte Survival-Lieferkette, Altar-Rituale, Kosten, Fehlschläge, Maschinen für Zutaten, Relaunch | QUELLTEXT WEIT |
| CP4 | PowerNodeRegistry, Battery, Conduit, drei Generatoren | Battery, Conduit, Obelisk/Prism/Aurem, 3D-Conduit, Wrench, gespeicherte Quellen, Pfad-/Energielogik; 39 CP4-Tests im Source | Komplette historisch gleiche Netztopologie und 39 Tests, Chunk/Redstone/Restart/2-Spieler in echter Welt | SOURCE BREIT |
| CP5 | 6 Maschinen | Essence Refiner, Calefactor, Armor Imbuer, Arcane Reconstructor/Deconstructor, Magician's Workbench als Block/BE/Menu/Rezepte; 41 CP5-Tests geschrieben | Full Armor-Infusion-Boni, Deconstructor NBT, Workbench-Automation, historische GUI/Animationen, Tests | SOURCE BREIT |
| CP6 | 13 Flicker, KI/Jars/Habitat/Lure | Alle 13 Operatoren, Modell/Flug/KI, Jar-/Lure-/Habitat-Mechanik, Originalsprites und 40 Tests im Source | Spezialaffinitäten teilweise nur Referenzformeln, einzelne Marker-/Transport-Fälle, 40 echte Tests/MP | SOURCE-CLOSED / UNTESTED |
| CP7 | Keystone/Portale/Sicherheit | Chest, Door, Trapdoor, Spell-Sealed-Door, Safe-Key, Rune Bag, Original-GUI, SavedData und sicherheitsorientierte Portale, Cross-Dim als Port-Erweiterung; 27 Tests | Originalportalparität, Permission/Redstone/Netzwerk, Warps nach Reload, 27 reale Tests | SOURCE-CLOSED / UNTESTED |
| CP8 | Bound/Staff/Foci/Seer Stone | Bound Sword/Pickaxe/Axe/Shovel/Hoe/Bow + Shield-Erweiterung aus CP2; historische Focus-Tiers und Filter; Staffs mit Channel/Mana/Reagenzien/Burnout/XP; Magitech; Seer Stone mit 5-Slot-Forge-GUI, LIGHT-Power, Redstone, Runen; Originalquell-PNGs; 11 CP8-Tests | Staff-Tiers/500-1000-2000-Portkapazitäten nicht 1:1, keine volle historische Seer-Relaisversorgung, Focus-Rezepte/GUI und Bound-Combat-/NBT-Tests; alle 11 CP8-Tests noch nicht durchgeführt | SOURCE-CLOSED / UNTESTED |
| CP9 | 10 Guardian-Bosse und 30 AI-Bausteine | 10 registrierte Guardian-Entities, ältere Rituale/Phasen-/Spezialfixes | individuelle 30 AI-Verhalten, Phasen, Spezialangriffe, Ritualbedingungen, Loot, Animation, echte Kampftests | PARTIAL |
| CP10 | Originalmobs/Summons/Rift/Broom | Dryad, Mage, Mana Creeper, Battle Chicken/Hell Cow; moderne Flicker-Entity | Hecate, Darkling, vier Elementals, Rift Storage, Chest Golem/Broom, AI, Spawn/Faction/Owner/Originaltexturen unvollständig oder unbelegt | PARTIAL / GROSSE LÜCKEN |
| CP11 | 32 Affinitätsfähigkeiten + 15 historische Armor-Infusioneffekte | Affinity-/Ability-Registries, viele Effekte, Armor-Imbuer-Maschine mit einigen Imbuements | alle 32 Wirkungen, alle Spezialinfusionen, Cooldowns, Immunitäten, alte Malusse, MP/Armor-Lebensdauer | PARTIAL |
| CP12 | Air Sled, reitbarer Besen, Slipstream, Marker, Barrier, Everstone etc. | Einzelne Utility-/Spell-Funktionen und nun Seer Stone (CP8) | **originales reitbares Air Sled und Broom fehlen**; Slipstream Generator, Astral Barrier, Crystal Marker, Everstone, Inert Spawner, weitere Utilitygeräte unvollständig | FEHLT ÜBERWIEGEND |
| CP13 | Witchwood-Biom, Ore/Flower/Meteor/Spawn/Loot/Journal | Teile von Ore-/Blumen-/Witchwood-Worldgen, Journal/Compendium | Witchwood Forest/Biome, historische Spawnraten, Dungeons/Loot, komplette Progression im frischen Seed | PARTIAL |
| CP14 | 1.047 PNGs, 110 OGG, 33 GUIs, 27 Container, Modelle/Animationen | Viele Originalgrafiken bereits in CP4–8, 3D Flicker, Boss-Geoassets, mehrere echte Maschinen-/Keystone-GUIs | kompletter Sound-/Sprite-/Animations-/Partikel-/HUD-/GUI-/Font-Abgleich fehlt; 1.10.2 Artvergleich nicht bei allen | PARTIAL |
| CP15 | JEI, Server, Modpack, Migration, finale JAR | Alte v0.67-Basis mit 70/70 damaligen Pflicht-GameTests und funktionierendem älteren Forge-Build dokumentiert | **aktuelle v1.66 nicht kompiliert/auf Server/Client gestartet**; JEI, Save-Migration, 2 Spieler 60+ Min, umfangreiches Modpack, finale reobf-JAR fehlen | RELEASE OFFEN |

## Konkret bestätigte Integrationsrisiken aus diesem Audit

**B1 – Garantierter Workflow-Script-Konflikt (höchste Priorität):**
- In **beiden** Workflows folgt nach `v166_cp8_staff_historical_nbt_migration.py` und dem v1.66-Source-Gate **nochmals** die Anwendung von `v139_cp7_spell_sealed_door.py` bis `v143_cp7_recipes_and_redstone_fix.py`.
- Dieselben v139–v143-Patches stehen **bereits vor v1.50/CP8** in der eigentlichen Patchsequenz.
- `v139` führt `add(".../EclipseSpellSealedDoorBlockEntity.java",...)` aus und wirft ausdrücklich einen Fehler, wenn die Datei bereits existiert. Zudem erwartet es die Gradle-Vorversion v1.38, die nach CP8 v1.66 nicht mehr vorliegt. **Der aktuelle vollständige Integrations-Workflow wird in seiner bestehenden Reihenfolge daher nicht bis zum Forge-Build kommen.**
- Die doppelten Schritte entfernen, ursprüngliche einmalige frühe CP7-Schritte beibehalten; danach die komplette Versionskette prüfen.

**B2 – Seer-Stone-Slot-Validierung mit normalen Stackgrößen:**
- `v160_cp8_seer_stone_original_filters.py` generiert `EclipseSeerStoneBlockEntity` mit `isItemValid(int slot,ItemStack stack)`, das bei `stack.getCount()!=1` ablehnt.
- `v164` implementiert die physischen Slots über `SlotItemHandler` mit `getMaxStackSize()==1`. Das GUI muss einen einzelnen Focus/eine Rune **aus einem Spielerstack mit mehreren Items** herausnehmen können. Aktueller `isItemValid`-Check kann das schon vor der einzelnen Slottransferentscheidung verhindern.
- Separate `mayPlace`-Validierung der Itemklasse und physische Slot-Obergrenze 1 bzw. gezielter Split ist nötig; positiven 64er-Stack-Shift-/Click-Test hinzufügen.

**B3 – Inhaltliche Originalabweichungen, absichtlich und unbelegt:**
- Cross-Dimension-Keyed-Gateways sind eine Erweiterung, nicht als Original 1.10.2 auszugeben.
- Drei gestufte Staff-Items und ihre Rezepte sowie die Kapazitäten 500/1000/2000 sind **Port-Gameplay**, nicht historisch belegt.
- Seer Stone bezahlt eine lokale CP4 LIGHT-Mana-Battery im 6-Block-Radius, **noch nicht vollständig** über die ursprüngliche Power-Node-/Relay-Infrastruktur; historischer Energieverbrauch nicht 1:1.
- Originalquell-Texturen aus öffentlichem 1.7.x-ArsMagica2 sind reale Originalgrafiken, aber nicht zwingend bytegleich zur Benutzer-JAR 1.10.2.
- 116/116 Rezeptzuordnung bedeutet **nicht**, dass sämtliche Materialien und Spezialfälle in Survival erreichbar sind.

**B3a – Weitere historische Spezialgegenstände nicht als vollständig portiert belegt:**
- Im originalen JAR-Audit ausdrücklich gelistet: `ItemEssenceBag`, `ItemLightningCharm`, `ItemLifeWard`, `ItemArcaneGuardianSpellbook` sowie `ItemCrystalPhylactery`-Sonderzustände. Die jetzige CP8-v1.66-Berichterstattung zeigt Foci, Staffs, Bound-Werkzeuge und Seer Stone, aber noch **keinen funktionalen 1:1-Abnahmenachweis** für diese zusätzlichen Originalgegenstände.
- Nicht automatisch als vollständig fehlend bewerten: manche Phylactery-/Essence- oder Spellbook-Funktionen können unter anderen modernen Klassen/Item-IDs aus früheren Patches vorhanden sein. In der letzten Roadmap expliziten Original-ID → Port-ID → Funktionstests-Abgleich verlangen.

**B4 – Ergebnisverwechslung:**
- Statische Source-Gates wurden eingebaut, **nicht erfolgreich ausgeführt**. Sie prüfen Code-Signaturen, nicht reale Zaubereffekte/Rendering/Netzwerk.
- 27 CP7 + 11 CP8 = **38 GameTests definiert, in v1.66 0 hier bestätigt ausgeführt**; alte 70/70 v0.67 gelten **nicht für v1.66**.
- Die Statuswörter `SOURCE-CLOSED` und `DONE` dürfen nie gleichgesetzt werden. Einige ältere Trackerzeilen (z. B. CP12 nennt Seer Stone noch fehlend, CP11 nennt Armor-Imbuer-Maschine noch fehlend) sind durch spätere Patches überholt; die Funktionen sind **teilweise vorhanden**, Details aber offen.

## Zusammenfassendes Urteil für die letzte Roadmap
1. **CP1–8: breite Quellcode-Implementierung**, aber noch kein aktueller nachgewiesener kompletter Build. CP6/7/8 sind Source-Meilensteine, keine Survival-Fertigstellungen.
2. **CP9–15: erhebliche echte Original-Systemlücken**, besonders AI/Bosse, Kreaturen, Affinitätswirkungen, Originalfluggeräte, Worldgen/Journal, Grafik/Sound und Release.
3. **Vor weiteren Features**: B1 beheben, Stacks/Slotverhalten B2 prüfen, Patchkette einmal gegen echten Forge-Upstream ausführen, Java17-Build, Client+Server-Smoke und ersten Survival-Zauber schaffen; dabei Fehler nicht beschönigen.
4. Dann in der letzten Roadmap **konkrete CP9–14-Implementierungen plus CP15-Abnahmekriterien**, abschließend Migration, JEI und finale JAR.
5. **Keine exakt messbare Gesamtprozentzahl** ohne die vollständige Original-zu-Port-Semantikmatrix mit Testständen. Eine rein subjektive `~75% Quellcode`-Zahl ist ein Planungswert, keine Abnahme oder Zusage der Spielbarkeit.

**Keine Source-Patches und keine GitHub-Actions-Läufe wurden für diesen Vergleich verändert oder gestartet.**
