# CP13 – Weltgenerierung, Witchwood und Journal – Phase 1 v2.49

**Datum:** 30. Oktober 2026  
**Status:** **CP13 PARTIAL / SOURCE-MILESTONE v2.49**, ausdrücklich **nicht DONE**.  
**Ziel:** Minecraft 1.20.1 · Forge 47.4.10 · Java 17.  
**GitHub-Branch:** `audit/arsmagica-v080-cp3-survival-acceptance`  
**Referenz:** Vom Benutzer gelieferte `ArsMagica2-1.10.2-1.5.1-19.jar`, in dieser Session lokal tatsächlich per `javap -c -p` ausgewertet.

## Bereits im 1.20.1-Upstream vorhanden (nicht doppelt portiert)

Die moderne Mod hat bereits die normalen und Deepslate-Vorkommen von **Chimerite, Vinteum, Topaz und Moonstone**, Sunstone im Nether, fünf Pflanzen (Aum, Cerublossom, Desert Nova, Tarma Root, Wakebloom), Witchwood-Baumblöcke/Sapling, Moonstone-Meteorite-ConfiguredFeature und BiomeModifier, 24 bestehende Chest-Loot-Tabellen sowie 175 Patchouli-Kompendiumseinträge. Darum werden *bestehende Forge-Weltgen- und Block-IDs wiederverwendet*. Die aktuelle Baumgeneration war aber fehlerhaft: `WitchwoodTreeGrower.getConfiguredFeature()` gab `null` für Einzelsetzlinge zurück.

## Echte neue CP13-Patches

| Patch | Implementierung | Historische Grundlage |
| --- | --- | --- |
| `v243_cp13_witchwood_small_tree_and_groves.py` | **Single-Sapling-Wachstum repariert**; extra kleiner Witchwood-Baum als Daten-Feature (4–6 Stammhöhe), großer Baum über vorhandene Mega-Feature-Registry; neues `witchwood_mixed_trees`-Feature mischt **10 % große** und 90 % kleine Bäume. Seltener dichter Witchwood-Hain mit 10 Setzversuchen/64 Forest-Chunks und `forge:add_features`-BiomeModifier. | Original `BiomeWitchwoodForest.getRandomWorldGenForTrees` macht `nextInt(10)==0` für große Bäume, `WitchwoodTreeSmall` hat `4+nextInt(3)`. **Nicht** dasselbe wie ein neuer eigenständiger Climate-Biome-Eintrag; dieser fehlt noch. |
| `v244_cp13_original_xp_journal.py` | **Original-Journal als echtes Item:** einmalige Bindung über Spieler-UUID, Schleichen lagert maximal 10 tatsächlich vorhandene XP ein, normaler Klick holt max. 10 gespeicherte XP zurück, Slot ist unstackbar und persistent, Anti-Overflow/Anti-Dupe, englische/deutsche Texte. Echtes ursprüngliches **Shapeless-Rezept Arcane-Affinity-Essenz + Writable Book**. | Per `javap` gegen `am2.items.ItemJournal` und `am2.defs.AMRecipes` geprüft; `Items.field_151099_bA` entspricht Writable Book. UUID-Bindung ist absichtlich sichere Port-Verbesserung gegenüber historischem Spielernamen. |
| `v245_cp13_witchwood_journal_gametests.py` | 9 echte Java-Forge-`@GameTest`-Methoden im Source-Set `src/main/java`, darunter Feature-Registry, Historisches Rezept, 10-XP-Buchung, Inhaberprüfung, NBT-Save/Reload und Negativfälle. | **Definiert; nicht ausgeführt.** |
| `v246_cp13_night_meteor_cycle.py` | **Seltene Mondstein-Meteor-Ereignisse bei Nacht**: Original-Fenster `14500<t<21500`, Level-Gate **10**, zufälliger Cooldown 12000–47999 Ticks in `SavedData`, bis 10 Landeversuche in der Nähe eines geeigneten Magiers, nur geladene Chunks, nur natürliche und BlockEntity-freie Oberflächen. Recycelt das existierende MeteoriteFeature. Neue per-Welt-Serverkonfiguration: `cp13_worldgen.night_meteor_impacts=false` (Standard AUS gegen Griefing), `meteor_min_magic_level=10`. | Original `MeteorSpawnHelper.tick/spawnMeteor`, `AMConfig.Meteor_Spawn_Min_Level`. Der originale fliegende `EntityThrownRock`-Meteor und Moonstone-Attractor gehören noch zum fehlenden Originalabgleich, **statischer Impact** ist eine Zwischenlösung. |
| `v247_cp13_meteor_gametests.py` | 4 Forge-GameTests: Nachtfenster, Intervalle, persistenter Welt-Cooldown und Wiederverwendung von `moonstone_meteorite`. | **Definiert; nicht ausgeführt.** |
| `v248_cp13_lost_journal_fragments_and_loot.py` | **Lost Journal** als vier unstackbare Fragmente mit originalem `title`/`story_part`-NBT, lesbar über Vanilla-`BookViewScreen` mit sicherer Client-/Server-Trennung. Kleine Lootchance in **Stronghold Library**, **Simple Dungeon**, **Abandoned Mineshaft** und **Woodland Mansion** durch Ergänzung der vier bestehenden Chest-Loot-Tables (bestehende Affinity Tomes bleiben). | Original `am2.items.ItemLostJournal`/`Story` Datenmodell geprüft. **Wichtig:** Die vom Benutzer gelieferte JAR enthält die historischen Story-Klassen, **aber keine Original-Story-Ressourcentexte**. Die vier Buchinhalte sind daher ausdrücklich *neu geschriebene Ersatzfragmente* – nicht 1:1 Original-Lore. |
| `v249_cp13_lost_journal_gametests.py` | 4 weitere Forge-GameTests: vier Varianten, geklemmte Bandnummern, Save-/Reload-NBT und Anti-Stack. | **Definiert; nicht ausgeführt.** |

## Verifikationslage

- **7 neue Implementierungs-/GameTest-Patches v243–v249** im GitHub-Branch gespeichert.
- **17 CP13-Forge-GameTests im main-Source-Set definiert**; **0 nachweislich ausgeführt**.
- Zusätzliche strikte source-only Gates `test_v247_cp13_source_gate.py` und `test_v249_cp13_lost_journal_source_gate.py` abgelegt.
- Aktueller **manueller Build-Workflow enthält alle 7 Patches in Versionsreihenfolge und einen echten `runGameTestServer`-Schritt nach erfolgreichem ForgeGradle-Build**, bevor ein Kandidaten-JAR veröffentlicht wird.
- **Dieser Workflow wurde nicht ausgeführt.** In der hiesigen Runtime ist Java 21 statt Java 17 verfügbar und GitHub-Git-Clone scheitert an DNS. Kein gepatchter Gesamtcheckout und keine neue spielbare JAR; daher weder Java-Kompilierung noch GameTest-Bestehen behaupten.

## Noch offenes CP13

1. **Eigenständiger natürlich generierender Witchwood-Forest-Biom-Eintrag** mit richtiger Overworld-Climate-Injektion, originalen Gras-/Laub-/Wasserfarben, Bäumen und Mobgruppen (Original: Wolf/Dryad jeweils Gewicht 5 und 4er Gruppen); die aktuelle Waldhain-Integration ist ein lauffähig gemeinter Fallback, *kein neues Biom*.
2. **Verteilungsabgleich von Erzen, Blumen, Mondstein-Meteoriten, Witchwood-Saplings** mit echten Forge-Generierungsstatistiken und Reload, ohne doppelte Daten-IDs.
3. **Historische Moonstone-Attractor-Flicker-Verknüpfung, originaler fliegender Meteor** und struktur-/claim-sichere Live-Animation (CP14 Grafik); opt-in Default gezielt gegen die vorhandenen zerstörerischen Modpack-Mechaniken.
4. **Original-Lost-Journal-Textquellen** – nicht in der JAR. Die jetzige Lesefunktion ist abgeschlossen, die Original-Prosa-Parität ausdrücklich offen.
5. **Weitere Dungeons/Ritual-Spawnorte**, historische Lootgewichte, echter Dungeon-Survival-Fortschritt, optional eigener Mage-Villager-Beruf und exakte Biome-Spawns.
6. Erfolgreicher Java17-ForgeGradle-Build, wirkliche Ausführung von 17 GameTests, in-world neue Chunks, 2-Spieler-/Serverneustart-/40-Modpack-Abnahme.

## Reproduzierbarer Test (wenn Java17, Netzwerk und kompletter Checkout verfügbar)

```bash
python3 arsmagica-fixes/build_without_actions.py --reset-upstream --gametest
```

**Freigabeentscheidung:** **CP13 läuft / v2.49 PARTIAL**. Ein `DONE` oder `spielbar` ist noch nicht gerechtfertigt. CP14 Präsentation und CP15 Release folgen erst danach.
