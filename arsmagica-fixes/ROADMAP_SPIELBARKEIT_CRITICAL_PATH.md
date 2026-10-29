# MC Eclipse – Ars Magica 2: Spielbarkeits-Roadmap (Critical Path)
**Stand:** 29. Oktober 2026, CP7 SOURCE-CLOSED v1.50, CP8 SOURCE-CLOSED v1.66, CP9 Source-Meilenstein v1.83, CP10 SOURCE-MILESTONE v2.01, CP11 SOURCE-CLOSED v2.15. **Ziel:** Minecraft 1.20.1, Forge 47.4.10, Java 17, Mod-ID `arsmagicalegacy`.
**Wichtig:** Diese Roadmap ist zusätzlich zum historischen `CP_STATUS_TRACKER.md`. Sie ersetzt die langfristige CP0–CP15-Originaltreue-Roadmap NICHT. Die neue Kennung `PLAY-CP` bezeichnet die Mindesthürden für eine erste stabil spielbare Survival-JAR.

## Harte Statusregeln
- **SOURCE**: Code/Python-Patch geschrieben; Erfolg weder beim Anwenden noch beim Forge-Build bewiesen.
- **BUILT**: vollständig angewendete Patchkette, Java 17 / Forge 47.4.10 kompiliert, Reobf/JAR erstellt und auf Client/Server ladbar.
- **VERIFIED**: echtes Survival-/GameTest-/2-Spieler-Ergebnis, inklusive Negativpfad und Save/Reload. Keine SOURCE-Arbeit automatisch als VERIFIED verbuchen.
- **Derzeit:** mehrere ältere Teilstände waren spielbar; der aktuelle v2.15-Quellcode ist **nicht** kompiliert oder als spielbar bestätigt. CP7 enthält **27 definierte, nicht ausgeführte** Forge-GameTests. Der Quellcode-Meilenstein ist v1.50 abgeschlossen, die Runtime-Abnahme nicht. CP8 Focus/Staff bis v1.54 quelltextseitig fortgesetzt. Details: `checkpoint-07-source-closure-v150.md` und `checkpoint-08-progress-v153.md`. Keine GitHub-Actions-Läufe vor Quotenfreigabe; die finale JAR bleibt bis zum Abschluss der Implementierung zurückgestellt.

## P0 – UNBEDINGT vor der ersten verlässlich spielbaren JAR
| Reihenfolge | Checkpoint | Pflichtfunktion | Historischer Bezug | Minimale Abnahme / Blocker | Zustand |
| --- | --- | --- | --- | --- | --- |
| 1 | **PLAY-CP0: Bootstrap & Compile** | Upstream `version/1.20.1` + v0.36-Overlay und **alle Patches bis v1.51** in richtiger Reihenfolge installieren; Java-17-Forge-Build; Registry, Assets, Menus, Datapacks; Client und dedizierter Server starten. | CP0/CP15 | Kein Python-Drift, kein Java-Compilefehler, kein `Registry Object not present`, kein Client-/Server-Startcrash. | **OFFEN** |
| 2 | **PLAY-CP1: Magischer Einstieg** | Arcane Compendium → Oculus öffnen/Forschung freischalten → Inscription Table speichern/finalisieren → Rezept über Buch und Feder → Crafting Altar → echten Spell als Item erhalten und wirken. | CP1/CP2/CP3 | Mindestens ein vollständiger normaler Survival-Durchlauf mit neuem Charakter, nach Relog weiterhin spielbar. Historische Oculus-/Inscription-Rechtsklick-Bugs ausdrücklich prüfen. | **SOURCE vorhanden, ABNAHME OFFEN** |
| 3 | **PLAY-CP2: Spells als Gameplay** | Spell-Registry, Formen/Komponenten/Modifier, Mana/Burnout/XP, serverseitige Cast-Events, Treffer/Blockziele, Spell-Stack-NBT. Basis-Matrix: Touch+Heal, Projectile+Magic Damage, Dig, defensiver Spell, ein Modifier; negative/rechtegeprüfte Casts. | CP2 | Alle fünf echten Spellpfade ergeben den beabsichtigten Effekt (kein Dummy); kein falscher Ressourcenverbrauch, Duplizieren oder Crash. **Alle 79/19/21** erst für die vollständige Originaltreue, nicht zwingend für einen ersten Spieltest. | **SOURCE teilweise, ABNAHME OFFEN** |
| 4 | **PLAY-CP3: Survival-Progression & Rezepte** | Alle Zutaten für den ersten Magiekreislauf erreichbar: Vinteum/Ores, Runen, Witchwood oder korrekte Alternativwege, buch-/maschinen-/altar-relevante Crafting-Rezepte; Loot und Worldgen beim neuen Weltstart. | CP3/CP13 | Ein neuer Spieler kann ohne Creative und ohne Cheats die Pflichtmaschinen und mindestens drei eigenständig entworfene Zauber herstellen. JEI/Recipe-Book zeigt gültige Pfade; keine unmöglichen Zutaten auf dem Pflichtweg. | **OFFEN** |
| 5 | **PLAY-CP4: Crafting Altar + Etherium** | Richtiger Altaraufbau, strukturelle Tiers, geordnete Items/Rituale, Obelisk/Energiequelle, Verbrauch/Fehlschlag, Speicherung; falls benötigt über Mana Battery/Conduit zu Altar und Maschinen. | CP3/CP4/CP5 | Mehrere Rezepte vollständig, kein negativer Etheriumgewinn/Overdraw, Altar kann nach einem echten Weltneustart weiterarbeiten; Basis-Energieversorgung in Survival erreichbar. | **SOURCE vorhanden, ABNAHME OFFEN** |
| 6 | **PLAY-CP5: Menüs/Inventare & Zugang** | Oculus, Inscription Table, Altar und alle zwingend benutzten Maschinen ohne Crash, mit echter GUI-Synchronisierung, Serverberechtigung, Slot-/NBT-Dauerhaftigkeit und sinnvoller Rezeptanzeige. | CP1/CP3/CP5/CP7 | Inventar öffnen (auch `E`), Shift-Klick, NBT-Item, Login/Logout, kaputte NBT-Daten und fehlende Schlüssel dürfen weder crashen noch duplizieren. Nicht verfügbare Zusatzsysteme dürfen keinen Pflichtfortschritt blockieren. | **SOURCE teilweise, ABNAHME OFFEN** |
| 7 | **PLAY-CP6: Speichern & Multiplayer** | Spielerforschung, Skills, Spells, Mana/Etherium, BlockEntities, Altarfortschritt und registrierte Portale speichern; Chunk-Unload und Serverneustart; serverautoritatives 2-Spieler-Spiel. | CP1–7/CP15 | Welt speichern → Server neu starten → mit zwei Spielern weiterspielen; keine verlorenen Spells, Energie-Duplikation, unberechtigte Zugriffe oder Dimension-Sackgassen. | **OFFEN** |
| 8 | **PLAY-CP7: Erste JAR-Abnahme** | Konsistente Forge-1.20.1-JAR, erforderliche Dependencies dokumentiert, Client-/Server-Smoke, normales Survival, kritische Regressionen abgeschlossen. | CP15 | Keine behauptete Spielbarkeit ohne erfolgreichen Build + echten Spieldurchlauf. **JAR-Erstellung erst nach dem von dir gewünschten Implementierungsabschluss**, nicht automatisch jetzt. | **OFFEN** |

## P1 – Für eine VOLLWERTIGE Ars-Magica-Erfahrung, nicht zwingend für den ersten spielbaren Kern
| Checkpoint | Inhalt | Warum nicht P0? |
| --- | --- | --- |
| **FULL-CP7: Keystone & Spell-Security** | Keystone Chest, Door, Trapdoor, Spell-Sealed Door, Rezepte und GUIs; Same-Dimension-Portale; optional Cross-Dimension; Schutz gegen Redstone, fehlende BE/NBT, Restart und 2-Spieler-Bypass. | Keine Voraussetzung, um den ersten Zauber zu lernen; **wenn die Blöcke ausgeliefert werden, müssen sie trotzdem sicher und funktionsfähig sein**. v1.51 quelltextseitig bearbeitet. |
| **FULL-CP8: Werkzeuge & Foci** | Original Lesser/Standard/Greater Focus-Tiers, Spell-Sealed-Rezept ohne Ersatzstoffe, Staff/Bound Equipment, Phylactery und Rüstung. | Spezialausrüstung und Rezept-Fidelity; eine funktionierende Basis-Magie ist vorher möglich. |
| **FULL-CP5: Maschinenparität** | Alle sechs historischen Maschinen mit vollständigen Sonder-NBT, Rezept-/Upgrade-/Etherium-Funktionen und historischer UI. | Maschinen mit Pflichtmaterialien gehören schon in PLAY-CP4; exotische Maschinenfunktionen können danach kommen. |
| **FULL-CP6: Alle Flicker** | 13 Operatoren, KI, Lure/Habitat, Animationen, Transport/Filter/Affinitäten, Redstone, Multiplayer. | Zusatzautomatisierung, nicht Voraussetzung für Spell Crafting. |
| **FULL-CP2/3: 1:1 Zauberparität** | Alle historisch vorhandenen Komponenten/Formen/Modifier, tatsächliche Semantik, sämtliche Originalrezeptfolgen mit Sondermaterialien und Negativtests. | Zentral für das Endziel „möglichst originalgetreu“, aber keine Voraussetzung für einen begrenzten ersten Survival-Spieltest. |
| **FULL-CP9/10/11/12/13/14** | Guardian-/Bosskämpfe, Mobs/Beschwörungen, 32 Affinitätswirkungen, Broom/Air Sled, alle Biome/Worldgen-Inhalte, Originalmodelle/Animationen/Sounds. | Inhaltstiefe/Originaltreue nach stabiler Basisspielbarkeit. |
| **FULL-CP15: Endrelease** | Später Regression aller Checkpoints, Migration vorhandener Welten, Modpack-Verträglichkeit, JEI, Dedicated Server, fertige Reobf-JAR. | Gehört zum finalen Restaurationsabschluss, nicht zum ersten erfolgreichen Spellentwurf. |

## CP8-Quellcodeabschluss v1.66 – noch keine Release-Abnahme
- **v1.59:** Staffs berechnen Burnout und geben bei erfolgreichen Zaubern wieder echte Magie-XP/Affinität.
- **v1.60:** der historische Seer Stone als tatsächlicher Verbraucher der Tier-Foci (5/10/15), Monster-/Spieler-/Kreaturen-/Gegenstandsfilter, Keystone-Runen, LIGHT-Etherium-Verbrauch, Redstone-Output und physisches Inventar.
- **v1.61:** sieben echte PNGs aus dem öffentlichen Original-Ars-Magica-Projekt; Vergleich mit der konkreten 1.10.2-JAR muss noch erfolgen.
- **v1.62:** Survival-Rezepte für Seer-Filter-Foci sowie ausdrücklich port-eigene Staff-Stufen.
- **v1.64:** 5-Slot-Forge-Menü mit originaler öffentlicher Seer-GUI, statt ausschliesslich Einlegen per Rechtsklick.
- **v1.66:** Staff-NBT wieder mit historischen Schlüsselbezeichnungen und Aliasen für vorhandene CP8-Speicherstände.
- **38 relevante CP7/CP8 Forge-GameTests definiert, 0 tatsächlich ausgeführt.** CP8 gilt als Quellcode-Meilenstein, nicht als verifiziertes spielbares Release. Quellenstand: `checkpoint-08-source-closure-v166.md`.
- **Erkannte Abweichungen für spätere Originaltreue:** Seer-Stone-LIGHT-Versorgung derzeit lokal statt kompletter historischer Relay-Grafik, provisorische 3 Staff-Kapazitäten/Port-Rezepte und nicht überprüfte Original-1.10.2-Ressourcen.

## CP8-Fortsetzung v1.55–v1.58 (29. Oktober 2026)
- **Staffs:** v1.55 ergänzt fortlaufende Zauber per serverseitigem Use-Tick, gezielten Reagenzverbrauch, keine kostenlose NBT-Ladung und 1:1-Mana-Aufladen. Die echte Staff-Kostenbalance ist noch zu testen.
- **Foci:** v1.56 ergänzt Player-/Creature-/Item-Filter-Foci mit echten Java-Entity-Prädikaten und Creative-Sichtbarkeit, aber historisch ungeprüften Rezepten und vorläufigen Texturen.
- **Magitech:** v1.58 liest als eigenständiges Item CP4-Mana-Battery-/Conduit-Zustand ohne Weltmutation. Historisches Rezeptmuster Nugget/Topaz eingefügt; Benutzer-JAR-Abgleich offen.
- **Tests:** v1.57 definiert vier CP8-GameTests (zusätzlich zu den 27 CP7-Gametests). Alle 31 sind **nur definiert, nicht ausgeführt**. Keine JAR. Bericht: `checkpoint-08-progress-v158.md`.

## CP8-Aktualisierung vom 29. Oktober 2026
- Bestehende Foci aus CP3 v0.83 waren bereits vorhanden. Der zuerst doppelte CP8 v1.51-Registry-Eintrag wurde im Patch vor Ausführung korrigiert; Originaltexturen und Rezepte bleiben erhalten.
- v1.52 ergänzte einen echten Charge Focus für bereits geschriebene CP5-Maschineneffekte. v1.53 ergänzt einen Spell Staff für tatsächliche serverseitige nicht-kanalisierte Zauber; v1.54 macht Charge Focus, Staffs und die bestehenden Bound-Items im Creative-Inventar sichtbar. **Kein Forge-Build / Spieltest bestätigt.**
- Weitere Fokusarten, Staff-Kanalzauber, Originalmodelle, Staff-Rezepte und Bound-Equipment-Tests gehören weiterhin zu FULL-CP8 und sind noch OFFEN.

## CP11 Quellcodeabschluss v2.09–v2.15 – 29. Oktober 2026
- **Affinitäts-Stabilität:** Locked-Flag über Clone/Netzwerksync erhalten, Lock/Unlock synchronisiert, Modifier bei Login/Dimension/40-Tick-Backup vollständig und idempotent, der Sonnen-/Wasser-Health-Malus nur bei tatsächlich erfüllten Bedingungen. Gebrechliche Reflection auf `CapabilityProvider.valid` aus dem originalen Upstream durch öffentliche Forge-Capability-LazyOptional ersetzt; ResourceLocation.NONE korrekt mit `.equals` verglichen.
- **Historische Block-Spezialfähigkeiten:** Lightstep platziert optional `cp11_mage_torch` (echter registrierter Leuchtblock mit Scheduled-Tick-Despawn nach 200 Ticks); FireProtection kann optional 3×5×3 Vanilla-Lava wie historisch zu Luft/Obsidian/Cobblestone umwandeln. **Beide opt-in, Forge-Serverkonfig Standard false**, daher keine automatische Weltmanipulation bei gemeinsamem Modpack. Opt-in/Claim- und Save/Chunk-Abnahme noch offen.
- **Mana-Rüstung repariert sich wieder originalorientiert:** Der Upstream-Bug „MageArmorItem repariert Gegenstände sogar ungetragen im Inventar, 5–10 Mana pro Haltbarkeitspunkt“ wurde entfernt. Pro getragener beschädigter Rüstung echte historische Materialkosten/Reparaturraten mit fraktionalem NBT-Bankkonto und **25% Fullset-Mana-Rabatt**; echte XP-Zufallsformel und Serverfaktor statt pauschalem 0.15x-Schaden. `archmage` ist in der Original-ItemsCommonProxy absichtlich auskommentiert, also keine Phantom-Items.
- **GameTest-Matrix:** zusätzliche **32 einzelne Live-Registry-Ability**, **14 einzelne tatsächliche Armor-Infusion-/Save-NBT**, **1 MageTorch-Ablauf**, **6 Affinity-Save-/Schutz-/Dupe-Negativ- und 3 Armor-Mana-Reparatur-Tests**. Zusammen mit v2.05/2.07 insgesamt **67 CP11-GameTests definiert**, **0 ausgeführt**. CP7–CP11 zusammen **135 definierte Tests**, zusätzlich zu CP0–CP6.
- **Closure:** `test_v215_cp11_final_source_gate.py`, ausführlicher Bericht `checkpoint-11-source-closure-v215.md`; beide GitHub-Workflows manuell und in Reihenfolge, **keine Actions gestartet**. **CP11 SOURCE-CLOSED – KEINE Release-Abnahme**, Version **v2.15**.
- **CP15 Freigabe bleibt P0:** gesamte Patchkette Python/Forge/Java17 bauen, ausführen, aktive 32 Affinity-Effekte + 14 Imbuements, 67 CP11-Tests, echte MP-/Graves-/Soulbound-/Mana-/Rüstung-/Crash-/Serverreload-Fälle. CP14 Original-Mesh, MageTorch-Skin, GUI/HUD, Animationsparität.

## CP11 Ausbau v2.02–v2.08 – 29. Oktober 2026
- **32 vorhandene Affinitäts-IDs:** keine doppelte Registrierung; bestehende 32 Event-/Tickpfade geprüft. Fehlerhafte globale Attributlöschung bei jeder einzelnen Affinitätsänderung durch Reconciliation aller aktiven Fähigkeiten ersetzt; korrekter Login/Respawn/Dimension-Lifecycle; Step Assist, Health Reduction, Magic Damage und PvP Thorns stabilisiert.
- **14 bestehende Tier-IV-Armor-Imbuements:** Alle Effektnamen im ursprünglichen CP5-Imbuer erhalten reale serverseitige Tick-/Event-Aktionen statt nur XP/NBT-Metadaten, mit gespeicherten Proc-Cooldowns, Slotgrenzen und Item-Durability. Original Cooldowns u. a. Life Saving 8000, Healing 6400, Water Breathing 4000, Dispelling 600. Original Lightstep-MageTorch und Lava-Konversion bleiben bewusst griefsichere Varianten, noch kein strenges Original-1:1.
- **Survival Armor XP:** Armor-Items sammeln nun eigene XP durch erlittene Kampftreffer und NPC-Kills; Werte gehen in ursprüngliche `AMArmorProperties.infusedXP` / `XPLevel`, die vierte Stufe bleibt Level 66. Historische konfigurierbare XP-Faktoren müssen mit CP13 geprüft werden.
- **Guardian-Ausrüstung:** Alle vier originalen ArmorItems jetzt historisches GOLD-Basismaterial; CP9-Earth-NETHERITE-Fehlport korrigiert. Alle neun tatsächlichen seltenen Guardian-Drops Soulbound markiert; ein markiertes echtes Relikt kann via Server PlayerDrops/Clone/Respawn einmalig wiederhergestellt werden. Diese Server-/Graves-/KeepInventory-Interaktion ist noch zu testen. Der echte Air Sled fehlt weiter bis CP12.
- **Tests:** elf CP11-Forge-GameTests **definiert, keine ausgeführt**. CP7–CP11 insgesamt 79 nur definierte Methoden; `test_v208_cp11_source_gate.py` statischer Check, Quellcode/Tracker/Manual-only-Workflows vorbereitet, kein CI-Lauf.
- **Status:** `checkpoint-11-progress-v208.md` – CP11 **PARTIAL**, aktuell keine kompilierte oder abgenommene v2.08-JAR. Vor endgültigem Abschluss 32 Fähigkeits-, 14 Imbuement-, Soulbound-/Regen-/ArmorXP- und Multiplayertests erforderlich.

## CP10 Quellcode-Meilenstein v1.93–v2.01 – 29. Oktober 2026
- **Richtiger Watery-Grave-Effekt:** Bereits registrierten AMBuff statt künstlicher Vanilla-Verlangsamung für Water Elemental. **Mana Elemental:** echte Mana-Capability initialisiert, Resource Save/Reload und Null-Mana-Tod gegen historische Selbstzerstörung.
- **Rift:** gebundener Player-Rift-GUI-Container (8-Block-Reichweite, Entity- und Dimensionslebensdauer), exakt zwei historische Korruptionsmuster (16 Wizard's Chalk + 4 Kerzen), Focus+Ender-Essence-Drop-Reagenzien, echte blockierbare Inert-Spawner-Itembelohnung – kein Gratis-Spawnerabbau.
- **Echte Magier:** ursprüngliche Light/Dark Mage gehören nicht mehr zu einer reinen `RandomLookAroundGoal`-Attrappe. Eigene Fraktionen, Server-Fernkampfschaden, Magielevel-Spawnprüfung, Runen-/Parchment-/Spellbook-Loot. Mage Villager mit echten Trades (noch Vanilla-Librarian statt eigenem CP13 Profession-/POI-Set).
- **Originalskins:** 12 LightMage + 10 DarkMage + WizardVillager, plus 6 Monster, insgesamt 29 historische öffentliche PNGs. **Renderermodelle sind noch vereinfachtes 1.20.1-Geometriemodell (CP14)**; echte NPC-Spellanimationen erst CP14-Fidelity.
- **GameTests:** 18 CP10-GameTests definiert, **null tatsächlich ausgeführt**. CP7–CP10 zusammen 68 relevante Forge-GameTests definiert; statisches Gate `test_v201_cp10_source_milestone_gate.py` angelegt und in beide rein manuelle CI-Workflows gehängt, nicht ausgeführt.
- **Beleg:** `checkpoint-10-source-milestone-v201.md` (Quellcode-Bestandsabschluss, kein Build/Test-/Survival-Beweis).
- **Nächste harte Hürde:** Integrations-Build per Java17/Forge47.4.10, Client/Dedicated-Server, Spawn-/Ritual-/Loot-/Mana-/Owner-/Multiplayertests, realer 40+ Modpack-Run und Reload aller 18 CP10-Tests. CP13 macht historische konfigurierbare Biome und eigenen MageVillager-Beruf, CP14 originale individuelle Modelle/Sounds/Animationen.

## CP10 Erweiterung v1.91–v1.92
- **Item-Modelle:** sechs echte Spawn-Eier nun mit generierten Vanilla-Template-Modellen, im Upstream bereits für vorhandene Eggs bestätigter Pfad.
- **Water Elemental:** eigenständiges Schwimmen und echte Unterwasseratmung, da die wiederhergestellten Ocean-Spawns sonst das Ertrinken bewirkt hätten.
- **Aktuelles Source-Gate:** `test_v192_cp10_source_gate.py`, weiterhin nicht ausgeführt. Bericht `checkpoint-10-progress-v192.md`, CP10 **nicht** abgenommen.

## CP10 erster Ausbau v1.84–v1.90 (29. Oktober 2026)
- **Kreaturen:** Hecate mit Hard-Unsichtbarkeit/Tageslichtschwäche und Darkling mit aggressivem Sprungangriff sind echte neue registrierte Mobtypen, keine Fake-Icons. Vier separate Earth-, Fire-, Water- und Mana-Elementals besitzen unterschiedliche serverseitige Angriffe und Ressourcenwirkungen.
- **Ressourcen:** 6 historische öffentliche Original-Mob-Skins, vorläufige 1.20.1-Humanoid-Renderer; die historischen Spezialmodelle/Animationen sind CP14-Originalabnahme, kein jetziger DONE-Status.
- **Welt:** 8 echte Forge-47.4.10 `forge:add_spawns`-Biome-Modifier gemäss historischen Biomen (Darklings Nether, Earth Berge, Water Gewässer, Mana Oberwelt, Fire Nether, Hecate beides) mit vorsichtigen, noch nicht originalverifizierten Gewichten; 6 Loot-Tables.
- **Rift:** Block-Rift-Zauber erzeugt nun eine echte 1–3-Reihen-Rift-Weltentity für 1200 Ticks, öffnet das vorhandene persönliche Rift-Inventar und nutzt Berechtigungen; Rituale für Inert Spawner und echte GUI-Lifecycle-Sicherheit offen.
- **Tests:** 6 CP10-Forge-GameTests **definiert, nicht ausgeführt**, statischer Source-Gate `test_v190_cp10_source_gate.py` in beiden weiterhin rein manuellen Integrationsworkflows. Mit CP7–9 nun **56 definierte, 0 auf v1.90 bestätigte ausgeführte** Testmethoden (ohne CP0–6).
- **Status:** `checkpoint-10-progress-v190.md`. CP10 ist **PARTIAL**, kein vollständiger neuer Forge-Build, kein getesteter Survival-Server, keine finale JAR.

## CP9 Guardian-Quellcode-Meilenstein v1.83 (29. Oktober 2026)
- **Boss-Stabilität:** v1.73 korrigiert Bossbar-Tracking am jeweiligen Boss statt nahe dem Weltursprung, Life Guardian ist nicht dauerhaft unverwundbar, sondern nur bei lebenden Minions; 2 HP/40 Tick Regeneration.
- **Verhaltensparität:** v1.74 Arcane Guard mit Richtungsschild+Knockback, v1.75 Water-Clone-Hit löst wieder einen echten Uber Spin aus. v1.82 Life-Minion-UUIDs mit Save/Restart-Rekonstruktion und Timeout für verwaiste Minions.
- **Original-Loot:** 4 funktionierende historische Relics v1.76 (Life Ward, Lightning Charm, Nature Scythe, Winter Arm), 4 tragbare Guardian-Rüstungsteile und echtes Arcane Spellbook v1.77, 9/10 reale 30%-Rare-Loot-Pools v1.78, 4 echte öffentliche historische Item-PNGs v1.79, sichere Rückkehr der Wurfwaffen v1.80. **Air Guardian Air Sled fehlt absichtlich bis CP12 die echte Flug-Entity hat.** Rüstungs-Sondereffekte werden in CP11, Original-Renderer/-Texturen in CP14 abgenommen.
- **Tests:** 12 zusätzliche CP9-GameTests **definiert, null bestätigt ausgeführt**, 50 definierte CP7+CP8+CP9-GameTests insgesamt, 0 hier bei v1.83 ausgeführt. Statischer Prüfer `test_v183_cp9_source_closure_gate.py` in beide weiterhin `workflow_dispatch`-only Workflows integriert, **nicht ausgeführt**.
- **Bauen erforderlich:** v1.83-Quellcode-Meilenstein ist NICHT erfolgreiche Integration/Originaltreue/spielbare JAR. Vor Release CP9-Kampf-, Loot-, NBT-/Reload-, Bossbar-, Client-, Dedicated-Server- und Modpack-Test zwingend.
- Siehe `checkpoint-09-source-closure-v183.md`.

## CP9-Start v1.67–v1.72 – historische Guardian-Kämpfe
- Bereits vorhanden: alle 10 Guardian-Entities, Bossbars, verschiedene 1.20.1-Ziele, echte Animation- und Spell-Goals. NICHT doppelt registrieren.
- Ergänzt: Nature Shield Bash (Knockback), Lightning Bolt Strike, Fire Dive+Nova (300-Tick-Cooldown, Schild 2/tick, Feuerheilung), Ender Protect und ursprüngliches Ender Rush ohne das alte Mehrfachtreffer-/Heilungsproblem.
- Alle 10 Boss-Loot-Tabellen erhalten quelltextseitig Original-0–3-Essenzwürfe und echte red/green/blue Infinity Orbs bei Player-Kills. Die 10 seltenen Original-Ausrüstungsdrops müssen später noch als **funktionierende echte Items** hinzugefügt werden.
- 30 historische AI-Dateien in `CP9_ORIGINAL_BOSS_AI_MATRIX_v169.json` den bestehenden/neuen Goal-Pfaden zugeordnet; 4 weitere Boss-GameTests definiert, NULL ausgeführt. CP9 bleibt PARTIAL.
- **Wichtiger tatsächlicher Blocker behoben:** Der doppelte CP7-v1.39–v1.43-Patchlauf NACH CP8 v1.66 wurde aus BEIDEN manuellen Workflows entfernt. Alle CP9-v1.67–v1.72-Skripte nur EINMAL nach CP8 eingereiht; Build dennoch nicht ausgeführt.
- Stand: `checkpoint-09-progress-v172.md` – aktueller Quellcode v1.72.

## Besonders gefährliche aktuell bekannte Lücken
1. **Aktueller v1.83-Stand noch nicht kompiliert**: Registry-/Event-/Java-API-Fehler können alle anderen Funktionen blockieren. Höchste Priorität, sobald lokale/extern erlaubte Builds möglich sind; GitHub Actions bleiben aus.
2. **Erster normaler Survival-Zauber nicht bestätigt**: Oculus/Arcane-Compendium, Inscription Table und Altar müssen als EINE Progressionskette abgenommen werden.
3. **CP3/CP4-/Maschinen-Abnahme fehlt**: korrekt gespeicherter Etheriumverbrauch, positive Generatoren, erreichbare Zutaten, Chunk/Save-Neustart.
4. **CP7-Portal- und Türsicherheit nur quelltextseitig**: Redstone, fehlende BlockEntities, Caster-Isolation und sichere Portalziele bis CP7 v1.50 abgesichert; 27 GameTests sowie Forge- und Survival-Prüfung bleiben offen. Cross-Dimension ist ausdrücklich eine **Port-Erweiterung**, keine ursprüngliche Funktion.
5. **Focus-Rezepte:** Die früheren Spell-Sealed-Ersatzstoffe wurden in CP8 v1.53 durch die drei Focus-Tiers ersetzt. Das ist noch weder gebaut noch im Survival bestätigt; echte Focus-Texturen/weitere Maschinenwirkung fehlen.

## Priorisierte nächste Arbeit
1. **CP7 v1.50 und CP8 v1.53 wurden in die manuelle Patchreihenfolge integriert** (ohne Workflow-Ausführung). Die noch nicht belegte Forge-/Survival-Abnahme und die historische Recipe-/GUI-/Portalparität bleiben offen. Danach den PLAY-CP0-Integrations-/Compile-Blocker priorisieren.
2. Anschliessend **PLAY-CP0–PLAY-CP5** systematisch auf Source-Lücken und Survival-Pflichtpfade prüfen, fehlende Implementierungen statt neuer Attrappen ergänzen.
3. **PLAY-CP6–7** bei wieder möglichen Builds / tatsächlichem Spieltest abnehmen. Keine künstlich hohen Prozentwerte aus Patchanzahl.
4. Danach FULL-CP8–14 für die beabsichtigte vollständige Original-Restauration. Die historische CP0–CP15-Roadmap bleibt verbindlich für das Endziel.

**Spielbar heißt:** Ein Spieler kann in einer frischen Survival-Welt vom Compendium aus über Oculus, Inscription Table, Energieversorgung und Altar dauerhaft echte Zauber herstellen und anwenden, ohne Absturz oder Datenverlust, und auf einem Server mit einem weiteren Spieler weiterspielen.
