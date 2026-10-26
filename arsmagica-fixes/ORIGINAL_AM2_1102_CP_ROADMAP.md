# Ars Magica 2 (Minecraft 1.10.2) → Ars Magica Restored (Forge 1.20.1)
## Reproduzierbarer Original-JAR-Abgleich und verbindliche Checkpoint-Roadmap

**Audit-Referenz:** vom Projektbenutzer bereitgestellte `ArsMagica2-1.10.2-1.5.1-19.jar` (**Version 1.10.2 / 1.5.1-19**, *nicht* die historisch abweichende 1.7.10-Version). SHA-256: `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. Die JAR-Datei selbst wird aus urheberrechtlichen Gründen **nicht** ins Repository kopiert; das Audit speichert nur Metadaten und Klassennamen.

**Port-Ziel:** Minecraft **1.20.1**, Forge **47.4.10**, **Java 17**, Mod-ID **`arsmagicalegacy`** (niemals `eclipse`).

**Quellbasis:** `MinecraftschurliMods/Ars-Magica-Legacy`, Branch `version/1.20.1`, plus unsere gestapelte Patchkette bis **v0.67 / PR #34**. `main` ist nicht gleichbedeutend mit dem fortgeschrittensten ungemergten PR. Als nächste Basis den zuletzt erfolgreichen PR verwenden, nicht bei v0.63 oder einer alten JAR neu beginnen.

### 1. Was die ORIGINAL-JAR tatsächlich enthält

Per Python-`zipfile` direkt aus der Original-JAR gelesen (keine Schätzung):

| Original-Kategorie | Gemessene Anzahl / Besonderheit |
| --- | --- |
| Dateien im ZIP | **3.236** |
| Alle `.class`-Einträge | **1.074**, davon **1.064** im Paket `am2` und 10 eingebettete AnimationAPI-Klassen |
| AM2-Top-Level-Klassen ohne Java-`$`-Hilfsklassen | **950** |
| PNG-Grafiken | **1.047** (davon 1.046 unter `assets/arsmagica2/`) |
| OGG-Sounddateien | **110** (74 `mob`, 28 `spell`, 8 `misc`) |
| Zauber-Komponenten | **79** direkte `am2/spell/component/`-Klassen |
| Zauberformen | **19** direkte `am2/spell/shape/`-Klassen, inklusive `MissingShape`; nicht alle sind unterschiedliche Survival-Formen |
| Zaubermodifikatoren | **21** direkte `am2/spell/modifier/`-Klassen, inklusive `MissingModifier` |
| Flicker | **13 konkrete Operatoren** plus Controller-Basis |
| Affinitätsspezialfähigkeiten | **32** `am2/affinity/abilities/Ability*`-Klassen |
| Rüstungs-Infusionen | **17** `am2/armor/infusions/`-Klassen, inklusive Registry/Grundklasse |
| Boss-Spezial-AI | **30** Klassen unter `am2/bosses/ai/`, inklusive Hilfstypen |
| Historische GUI-Klassen | **33** direkt in `am2/gui/`, darunter GUI-Helfer |
| Historische Inventar-Container | **27** direkt in `am2/container/`, inklusive Inventarklassen |

**Wichtig für Prozentwerte:** Klassen-/Bildzahlen sind **kein** Funktions-%: `EntityWaterGuardian` kann als neu gestaltete Klasse existieren, ohne sämtliche historischen Angriffe zu beherrschen; umgekehrt ersetzt eine `GenericSpellModifier`-Klasse mehrere alte Java-Klassen.

### 2. Bestätigt bereits vorhanden – nicht neu schreiben

Die bestehende 1.20.1-Basis und unsere Patches enthalten einen echten Spell-Engine-Kern, Mana/Burnout, Oculus/Skilldaten, viele Komponenten und Buffs, Mage-/Battlemage-Rüstung, 10 Guardian-Entities mit modernen Geo-Assets, Obelisken, Celestial Prism, Black Aurem, Witches' Chalk, Teile von Worldgen sowie GUI-/Netzwerk-Infrastruktur.

| System | Stand bis v0.67 | Was noch NICHT als 1:1 fertig gilt |
| --- | --- | --- |
| Spell Casting & Skill-Unlocks | 1.20.1-Basis + v0.37–0.45; 10 Skill-Ritualtests laufen | **79 Komponenten / 19 Formen / 21 Modifier** der Referenz semantisch einzeln abgleichen; Spezialketten, Mana, PvP |
| Spell Crafting/Altar | Altar implementiert; **15 historische Rezeptsequenzen** in v0.47 und v0.66 einzeln restauriert; v0.67 Persistenz/Verbrauch | restliche Rezepte, vollständige ursprüngliche Oculus→Inscription→Altar-Führung, GUI, Power/Stabilität, Fehlversuche |
| Keystone | v0.54/59–61: Portal mit Key, echte Runenslots und Bag, benannte Presets, lockbares Receptacle | ursprüngliche anderen `IKeystoneLockable`-Blöcke, vollständige Portal-Registry, Cross-Dimension, Original-GUI |
| 13 Flicker-Operatoren | v0.39/55/57: als konkrete Funktionen vorhanden, u. a. Packed Earth aus echten Itemvorräten | originale Filter/Foci, Habitat/Lure/Controller, Energie, alle Betriebsmodi und Chunk-Sicherheit |
| Binding & Summons | v0.40/48–53/58: gebundene Werkzeuge, Katalysatoren, Phylactery, Battle Chicken/Hell Cow | Bound Shield/Hoe/Bow-Spezialfälle, echter Kampf/MP, Besitzerlogik, originale Spezial-Assets |
| Guardians | 10 Bosse in der Portbasis, v0.44 Boss-Phasen und v0.63–65 Ritualfixes | alle **30** historischen Boss-AI-Bausteine semantisch vergleichen; Loot/Modelle/Rituale in echten Welten |
| P0 GameTests | **v0.67 CI-Lauf 39673357766: 70/70 Pflicht-GameTests erfolgreich**, Forge/JAR/Server geprüft | echte interaktive Client-, Survival-, 2-Spieler-, Chunk-Reload- und Update-Tests. `runClient`-Smoke mit Timeout + `exit 0` ist kein Vollbeweis |

### 3. Größte klar erkennbare funktionale Lücken aus den ORIGINAL-KLASSEN

Die historischen Klassen sind **in der 1.20.1-Basis nicht als gleichwertige registrierte Blöcke/Block-Entities nachgewiesen**. Sie sind keine nachträglichen Erfindungen, sondern tatsächlich in der Original-JAR enthalten:

- **Energie & Maschinen:** `BlockManaBattery`, `BlockEssenceConduit`, `BlockEssenceRefiner`, `BlockCalefactor`, `BlockArmorInfuser`, `BlockArcaneReconstructor`, `BlockArcaneDeconstructor`, `BlockBrokenPowerLink`; dazu `am2/power/PowerNodeRegistry`, `PowerNodePathfinder`, `PowerNodeCache`, `TileEntityAMPower`. Obelisk/Prism/Aurem sind bereits im Port, **aber kein vollständig originales Leitungs-/Knoten-/Maschinennetz** nachgewiesen.
- **Transport, Utility und Lagerung:** `ItemAirSled`/`EntityAirSled`, `EntityBroom` (v0.39 hat nur eine automatisierende Broom-Annäherung, nicht das Original-Mob), `BlockSlipstreamGenerator`, `BlockAstralBarrier`, `BlockCrystalMarker`, `BlockSeerStone`, `BlockEverstone`, `BlockInertSpawner`, `BlockSummoner`, `BlockMagiciansWorkbench`, `BlockKeystoneChest`, `BlockKeystoneDoor`, `BlockKeystoneTrapdoor`, `BlockSpellSealedDoor`.
- **Magische Ausstattung:** `ItemEssenceBag`, `ItemFlickerJar`, `ItemFocusCharge`/`Creature`/`Greater`/`Item`/`Lesser`/`Mana`/`Mob`/`Player`/`Standard`, `ItemSpellStaff`, `ItemBoundShield`, `ItemLightningCharm`, `ItemLifeWard`, `ItemArcaneGuardianSpellbook` und besondere Guardian-Rüstungen.
- **Armor Imbuement:** Original mit `DamageReductionImbuement`, `Dispelling`, `FallProtection`, `FireProtection`, `Freedom`, `Healing`, `HungerBoost`, `JumpBoost`, `LifeSaving`, `Lightstep`, `MiningSpeed`, `Recoil`, `SwimSpeed`, `WaterBreathing`, `WaterWalking` sowie Tier-/Registry-Regeln; nicht mit normaler Mage-Rüstung verwechseln.
- **Kreaturen/Animationen:** `EntityDarkling`, `EntityHecate`, `EntityManaElemental`, `EntityFireElemental`, `EntityWaterElemental`, `EntityEarthElemental`, `EntityFlicker`, `EntityRiftStorage` und ihre AI/Renderer; 10 Guardian-Bosse sind vorhanden, aber identische ursprüngliche Spezialangriffe, Factions, Effekte und Loot müssen nachgewiesen werden.
- **Spezial-GUIs:** Original enthält `GuiArmorImbuer`, `GuiEssenceRefiner`, `GuiCalefactor`, `GuiMagiciansWorkbench`, `GuiSeerStone`, `GuiRiftStorage`, `GuiFlickerHabitat`, `GuiSummoner`, `GuiArcaneReconstructor` und `GuiArcaneDeconstructor`. Für registrierte Maschinen sind echte Inventarslots, C2S-Prüfung und Fortschrittsanzeigen nötig, nicht bloß UI-Texturen.
- **Affinitäts-Fähigkeiten:** Die 32 `Ability*`-Typen erfordern historischen Tick-, Cooldown-, Resistenz-, Malus- und Multi-Player-Abgleich; `AMAbilities`-ResourceLocations aus dem Port alleine reichen nicht als Nachweis.

### 4. Verbindliche Checkpoint-Roadmap (wie bei Weapon Cases)

**Jeder CP liefert:** echte Registry/Items/Blocks/Entities, funktionierende Survival-Mechaniken, vollständige nötige Assets, Rezepte/Creative-Sichtbarkeit, positive UND negative GameTests, dokumentiertes Änderungsprotokoll, Forge-Reobf-JAR-Kandidat. Ein CP darf erst nach bestandenem Build und realen Tests als fertig bezeichnet werden.

| CP | Arbeitspaket | Konkrete Aufgaben / Ende-Bedingung | Priorität |
| --- | --- | --- | --- |
| **CP0** | Original-JAR-Audit & Baseline | Referenz 1.10.2 verifizieren; diese Lückenliste; v0.67 als Basis fixieren; alle weiteren CPs darauf stapeln | **Jetzt** |
| **CP1** | Spielen, Zauber herstellen, Release-Gate | echtes Crafting-Tutorial im Arcane Compendium / JEI, Oculus-Freischalten, Inscription Table → Spell Recipe → Altar → Spell; Server-Sync, 2-Spieler-Smoke, klare JAR/Version/Installationshinweise; Client-Smoke darf Crash nicht als Erfolg maskieren | **P0** |
| **CP2** | Alle originalen Zauber | 79 Component-/19 Shape-/21 Modifier-Klassen als Referenzmatrix mit Gameplay-Abgleich; `Mark`, `ManaLink`, `ChronoAnchor`, `Leap`, `Appropriation`, `Accelerate`, `Toggle`, `Contingency_Hit` besonders untersuchen; Kombinations- und Gegenbeispiel-Tests | **P1** |
| **CP3** | Vollständiges Spell-Crafting & Altar | übrige historische Rezeptabfolge (15 bereits konkret geprüft), 100-%-Reagent-Reihenfolge, Altar-Tier/Multiblock/Power, Parchment-/Rune-/Catalyst-Verbrauch, Reload/Rollback, Tooltips, echte crafting GUI | **P1** |
| **CP4** | Power-Netz & Mana-Batterien | `PowerNodeRegistry`/`Pathfinder`, Etherium-Transfer, Distanzen, Verbrauch, Chunk-Unload, Mana Battery, Essence Conduit, Obelisk/Prism/Aurem-Verknüpfung und gesicherte Speicherung | **P1** |
| **CP5** | Sechs Originalmaschinen | Essence Refiner, Calefactor, Armor Imbuer, Arcane Reconstructor, Arcane Deconstructor, Magician's Workbench: Block, BE, GUI, Rezepte, Etherium, Automation, Chunk-Save | **P1** |
| **CP6** | Original-Flicker-System | 13 Operatoren mit originalen Item-/Mobfiltern, Flicker Focus/Jar, Lure/Habitat, Inventar, GUI, Redstone, Energie, Antidupe, Chunkgrenzen; operatorweise Tests | **P1** |
| **CP7** | Keystone + abschließbare Blöcke | Keystone Chest, Door, Trapdoor, Spell-Sealed Door, Container-GUI, Verschluss/Wiederherstellung, Kombinationsliste, Portal-Persistenz/-Cross-Dimension, Rechte/MP | **P1** |
| **CP8** | Binding & Spezialausrüstung | Sword/Pickaxe/Axe/Shovel/Hoe/Bow/Shield, Spell Staff, Focus-Klassen, Phylactery, Lebensdauer/Drops/Owner/Mana/NBT mit echten Item-Stacks und MP-Tests | **P2** |
| **CP9** | Alle 10 Guardian-Bosse | 30 historische Boss-AI-Klassen auf 10 Guardians abbilden: Angriffe, Phasen, Ritualbedingungen, Loot, Spezialmodelle, Sounds und Kampfbalance | **P2** |
| **CP10** | Kreaturen & Special Summons | Darkling, Hecate, Elementals, Flicker, Rift Storage, Chest Golem/Broom, Battle Chicken/Hell Cow, Spawn-Biome, AI, Ownership, Loot/Textures | **P2** |
| **CP11** | Affinity & Armor Imbuement | 32 aktive/passive Spezialfähigkeiten, Affinity-Malus und Resistenzen; alle historischen Armor-Imbuements mit Stufen, Ausrüstung, Persistenz und GUI | **P2** |
| **CP12** | Reisen & magische Werkzeuge | echtes reitbares Air Sled, Original-Broom, Slipstream Generator, Crystal Marker, Astral Barrier, Everstone, Seer Stone, Inert Spawner, sichere Teleport-/Dimensionwechsel | **P2** |
| **CP13** | Weltgenerierung & Fortschritt | Witchwood Biome/Forest, Flower-/Ore-/Meteor-Generation, Dungeons/Ritual-Spawns, Loot, Lost Journal/Compendium, Survival-Progression und Konfiguration | **P2** |
| **CP14** | 1:1 Präsentation | Original-Compendium-/Oculus-/Altar-/Maschinen-GUIs, HUD, 3D-Modelle, Animationen, Partikel, 110 Originalsound-Vergleich, Lokalisierung; **keine** ungeprüften Originalassets redistribuieren | **P3** |
| **CP15** | JEI, Modpack & Abschluss | alle Rezepte JEI-korrekt, Crash-/Performance-/Migrationstests, Forge 47.4.10/Java 17, 40+ Mods, mindestens 2 Spieler 60 Minuten, reproduzierbare Release-JAR | **P0 vor Freigabe** |

### 5. Geschätzter Fortschritt – transparent statt fiktiver 1:1-Zahl

Eine auf **Existenz/Spielbarkeit** bezogene vorläufige Einschätzung bleibt ungefähr **55 %**, mit erheblicher Unsicherheit (etwa **45–65 %**). Das ist **KEINE** durch einen vollständigen Original-zu-Port-Funktionstest gemessene Abdeckungsquote. **Exakt messbar** ist bisher nur die v0.67 CI-Basis: **70/70 verpflichtende Forge-GameTests erfolgreich**. Diese 70 Tests umfassen **nicht** alle 950 Original-Top-Level-Klassen und schon gar nicht alle ursprünglichen Mechaniken.

**Abnahmeform:** Pro CP künftig ein `checkpoint-NN-evidence.md` mit überprüften Originalklassen, Codepfad, Testnamen, negativer Regression, GitHub-Workflow-Run, Gegenprobe im Survival und aktualisiertem `done/partial/missing`-Zähler. Fehlende funktionale Belege dürfen nicht als `done` gezählt werden.

### 6. Sofort nächste Umsetzung

**CP1 zuerst abschließen:** Der Benutzer möchte einen Zauber tatsächlich vom Spielstart bis zur fertigen Spell-Item-JAR herstellen können. Konkret: Ablauf **Arcane Compendium craften → Oculus Fähigkeiten freischalten → Inscription Table Rezept erstellen → Altar mit vollständiger Struktur, Etherium und Zutaten versorgen → Spell herstellen → anwenden**. Für jeden Schritt prüfen, ob die 1.20.1-Version das echte UI und die Fehlermeldung besitzt, und echte Survival-GameTests ergänzen. Bei Problemen CP1 blockiert melden, nicht CP3 als „fertig“ markieren.

---
**Audit-Methode:** ZIP-Zentrale der hochgeladenen Original-JAR; Klassen- und Ressourcen-Namen als Referenz, Abgleich mit der v0.67-Forge-Patchkette sowie dem 1.20.1-Upstream-Registry-/API-Stand. **Keine** automatischen Aussagen über semantische 1:1-Funktion allein aus gleichen oder unterschiedlichen Dateinamen.
