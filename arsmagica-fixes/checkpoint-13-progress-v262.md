# CP13 – Historische Weltgenerierung & Meteor-Attraktor – v2.62

**Stichtag:** 30. Oktober 2026  
**Branch:** `audit/arsmagica-v080-cp3-survival-acceptance`  
**Minecraft:** 1.20.1 · Forge 47.4.10 · Java 17  
**Originalquelle:** vom Benutzer bereitgestellte `ArsMagica2-1.10.2-1.5.1-19.jar`, bytecode-geprüft mit `javap -c -p`.

**Status: CP13 SOURCE-MILESTONE v2.62 – NICHT technisch abgenommen.**  
**42 CP13 GameTests definiert, 0 ausgeführt. Kein bestätigter Forge-Build und keine neue spielbare v2.62-JAR.**

## Änderungspaket v2.55–v2.62

| Patch | Echter Quellcode / Validierung |
| --- | --- |
| **v2.55** `v255_cp13_original_ore_veins_and_distribution.py` | Vorhandene Overworld-Ore-Features exakt an Original-1.10.2-Parameter angepasst: **Vinteum** 4er-Ader, 6 Versuche/Chunk, Y **10–44**; **Chimerite** 6er-Ader, 8 Versuche/Chunk, Y **10–79**; **Blue Topaz** 6er-Ader, 8 Versuche/Chunk, Y **10–79**. Vorhandene Forge Overworld BiomeModifier und Stone/Deepslate Ore Targets bewahrt; alte Topaz-Luft-Freilegungsreduktion entfernt. **Alle fünf** vorhandenen Blumen-Patch-Features mit **64 Platzierungsversuchen** geprüft. Ihre moderne Seltenheit wurde bewusst nicht wahllos erhöht. |
| **v2.56** `v256_cp13_original_ore_gametests.py` | Vier echte Forge-GameTest-Methoden, die den konfigurierten Erztyp, die historische Adergröße, beide modernen Ore Targets und die PlacedFeatures in geladenen Registries prüfen. |
| **v2.57** `v257_cp13_moonstone_attractor_flicker_integration.py` | Fehlenden **historischen Moonstone-Attractor** angeschlossen: Der zuvor irrtümlich nur Items ansaugende CP6-Flicker-Modus 9 registriert nun nach **real bezahlten 10 Etherium pro 100-Tick-Operation** einen geladenen Attraktor. CP13 `EclipseNightMeteorCycle` sucht innerhalb **128 Blöcken** um einen geeigneten Spieler; Meteor-Zielspanne wird von **64 auf 4 Blöcke** reduziert. Auswahl nutzt echte Focus-in-Habitat-BE, Redstone-Sperre, bereits geladene Chunks, ca. 201-Tick-Heartbeat-TTL und dimensionsspezifische schwache Level-Referenzen; kein Geld-/Etherium-/Meteor-Spam beim Neustart. Meteoriten bleiben standardmäßig **deaktiviert**, bis Betreiber den Opt-in aktivieren. **Bugfix:** natürliche Grasblöcke, Farne und Blumen sind keine falschen Ausschlussgründe mehr; Kisten/BlockEntities und ungewöhnliche Baublöcke bleiben abgewiesen. Eine vollständige Claims-API-Integration fehlt. |
| **v2.58** `v258_cp13_moonstone_attractor_gametests.py` | Fünf Forge-GameTests für Original-Energiepreis, 100-Tick-Takt, 128er-Radius, Meteor-Zielspanne 64→4 und Negativfall ohne physischen Flicker-Fokus. |
| **v2.59** `v259_cp13_original_essence_micro_pools.py` | Originales **AM2PoolGen** als separates `Feature<NoneFeatureConfiguration>`, vier (2×2) echte `arsmagicalegacy:liquid_essence`-Quellblöcke, **ein Versuch pro 25 Overworld-Chunks** mit Terrain-/BlockEntity-/Luftprüfung und ohne generation-overlap mit Nachbarchunks. Beibehaltung der **großen Essence Lakes** aus v2.53; **keine zweite Flüssigkeitsregistrierung**. |
| **v2.60** `v260_cp13_essence_micro_pool_gametests.py` | Vier Forge-GameTests für tatsächliche FeatureRegistry, ConfiguredFeature, PlacedFeature und alte 1/25-Verteilungsmetadaten bei Wiederverwendung des vorhandenen Liquid-Essence-Blocks. |
| **v2.61** `v261_cp13_rare_original_witchwood_giants.py` | Zusätzliche historische **1/35-Chunk-Versuche** für einzelne große Witchwood-Bäume auch in normalen Overworld-Biomen, mit schon vorhandenem WitchwoodTree-ConfiguredFeature; reguläre Waldhaine und neues Witchwood-Forest-Biom bleiben unverändert. Die historische unmittelbar danach ausgeführte Aum-Verzierung ist noch nicht 1:1 integriert. |
| **v2.62** `v262_cp13_rare_witchwood_giant_gametests.py` | Zwei weitere Forge-GameTests, welche die seltenen großen Witchwood-Bäume und den unveränderten Wald-/Hain-/Biom-Registry-Eintrag prüfen. |

## Technischer Quellcode-Abgleich und Build-Pfad

- Über GitHub-Dateiliste und Workflow-Inhalt geprüft: **20/20 CP13-Patches v243–v262 in korrekter Reihenfolge** eingetragen, keine doppelten Kommandos, keine fehlenden GitHub-Dateien.
- `test_v262_cp13_original_worldgen_source_gate.py` erstellt und in Workflow integriert. Prüfungen umfassen historische Erz-Adergrößen/Y-Höhen/Versuche, fünf Blumen-Konfigurationen, bezahlte CP6→CP13-Meteor-Attraktor-Anbindung, 2×2-Micro-Pools, seltene Witchwood-Riesen sowie **42 Forge-GameTest-Methoden**. Gate hat `forgeJava17BuildVerified=false` und `gameTestsExecuted=0`; **noch nicht ausgeführt**.
- Der Workflow besitzt den echten `./gradlew --no-daemon --stacktrace build`-Schritt und `runGameTestServer` vor der Release-JAR-Prüfung. Beide **nicht in dieser Session ausgeführt**; Git-Klon über DNS nicht möglich, vorhanden nur JDK 21 statt des benötigten Java 17.

## Historische Referenzen

- `am2.world.AM2WorldDecorator`: Vinteum 4/6/Y10..44; Chimerite 6/8/Y10..79; BlueTopaz 6/8/Y10..79; `nextInt(25)==0` für kleine Essence-Pools; `nextInt(35)==0` für große Einzel-Witchwood plus optionalen Aum-Folgeschritt.
- `am2.world.AM2PoolGen`: bedingte vier 2×2 Essence-Flüssigkeitsquellen, nicht die großen 3D-Essence-Lakes.
- `am2.blocks.tileentity.flickers.FlickerOperatorMoonstoneAttractor`: **100 Ticks**, **10 Etherium**, **128 Block Reichweite**; die Originalmethoden registrierten aktive Habitats im Speicher.
- `am2.world.MeteorSpawnHelper`: Nach Entdeckung eines nahe gelegenen Attraktors verringert sich die horizontale Zielfensterbreite von **64 auf 4**; bis zu zehn Landungsversuche.

## Was für CP13 immer noch fehlt

1. **Build-/Laufzeit-Abnahme:** Java17 ForgeGradle, 42 tatsächlich erfolgreiche CP13-GameTests, Dedicated Server, frische Chunks und Spieltests nach Save-/Reload und mit 2 Spielern (auch mit/ohne optionales TerraBlender).
2. **Weltgenerierungs-Sampling:** reale pro-Chunk-Häufigkeiten von Erz, fünf Blumen, Witchwood und Seen; Modpack-Interaktionen sowie Spawngewichte und sicherer Meteor-Einschlag.
3. **Historischer Feinschliff:** die große Einzel-Witchwood-**Aum**-Nachgenerierung, originalgetreuer See-Algorithmus, originale **Moonstone-Meteor-Flugentity** (visuelle Darstellung im CP14), eventuell weitere Ritual-/Dungeon-Spawns.
4. **Lost-Journal-Originalprosa:** Die vom Benutzer bereitgestellte JAR enthält die alten Java-Klassen, aber keine Story-Textressourcen; die v2.48-Ersatzfragmente sind bewusst nicht als Original-Story deklariert.
5. **Volle Release-Abnahme CP15** erst nach sämtlichen CP-Funktionalitäten.

### Prüfen ohne GitHub Actions (Java 17 und kompletter Git-Checkout erforderlich)

```bash
python3 arsmagica-fixes/build_without_actions.py --reset-upstream --gametest
```

**Fazit:** Für CP13 sind die wichtigsten offenen Weltgen-Lücken jetzt als **SOURCE v2.62** implementiert. Ohne kompilierte, geteste Laufzeit gilt CP13 ausdrücklich nicht als `DONE`.
