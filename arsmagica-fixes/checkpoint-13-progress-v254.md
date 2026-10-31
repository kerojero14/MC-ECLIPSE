# CP13 – Witchwood Forest & Essence Lakes – Quellcode v2.54

**Stand:** 30.10.2026 · Minecraft 1.20.1 / Forge 47.4.10 / Java 17  
**Repository:** `kerojero14/MC-ECLIPSE`, Branch `audit/arsmagica-v080-cp3-survival-acceptance`  
**Status:** **CP13 IN ARBEIT – SOURCE v2.54, KEIN bestätigter Forge-Build oder Spieler-Test**.

## Neue CP13-Patches v2.50–v2.54

| Patch | Im Source implementiert |
|---|---|
| `v250_cp13_witchwood_forest_biome_data.py` | **Eigenständige** `arsmagicalegacy:witchwood_forest`-Biome-Registry-JSON mit 11 Minecraft-Generation-Stufen, Vanilla-Ores/Carvern, exakten Original-JAR-Farben und 10 Witchwood-Bäumen je Chunk. Aus `am2.world.BiomeWitchwoodForest` bytecode-geprüft: Wasser **666226**, Gras/Laub **14411493**, Himmel **6724095**; **Wolf und Dryad je Gewicht 5, Gruppen exakt 4**. Extra Overworld-Biometag ermöglicht die bereits bestehenden Forge-Erzmodifier; keine doppelten Ore-/Entity-Registrierungen. Die existierende `witchwood_mixed_trees`-Selektion aus v2.43 hat 10 % Mega-Witchwood. |
| `v251_cp13_terrablender_overworld_region.py` | Tatsächliche Overworld-Klimaregion `EclipseWitchwoodForestRegion extends terrablender.api.Region`, mit `VanillaParameterOverlayBuilder`, gemäß offizieller TerraBlender **1.20.1**-API. Registrierung über FMLCommonSetupEvent, nur bei geladenem TerraBlender. **Optionaler Build-/Dev-Lauf-Dependency** auf TerraBlender Forge **1.20.1-3.0.1.10** (`maven.modrinth:kkmrDlKT:zGconCHG`), `mods.toml` `mandatory=false`. Keine Bibliothek ins Mod-JAR gebündelt. Region mit Gewicht 2 und humid/neutral/inland Klimapunkten, um die Vanilla-Overworld nicht flächendeckend zu überschreiben. |
| `v252_cp13_witchwood_forest_gametests.py` | **6 Forge-GameTests** im Main-Source-Set für Biome-Registry, exakte Wolf-/Dryad-Gewichte, Forestry-Feature-Registry, optionale TerraBlender-Region und Biom-Klima. Definiert, nicht ausgeführt. |
| `v253_cp13_essence_lakes_witchwood.py` | **Essence Lakes**: Wiederverwendung des existierenden `arsmagicalegacy:liquid_essence`, echtes Vanilla-`Feature.LAKE` mit Stone-Rand, placed feature `witchwood_essence_lake`, historischer **1/4-Versuchsanteil** in der Witchwood-Forest-Generation. Der alte WorldGenEssenceLakes-Algorithmus ist komplexer; diese 1.20.1-Implementierung ist eine semantische Annäherung, keine 1:1-Geometrie. Aus Sicherheitsgründen bislang nur im neuen Witchwood-Biom, nicht in sämtlichen normalen Wäldern/MAGICAL-Biomen. |
| `v254_cp13_essence_lake_gametests.py` | **4 Forge-GameTests**: registriertes Lake-Feature, Placed-Feature, einzige bestehende Liquid-Essence-Blockregistry und weiterhin aktives Witchwood Forest-Biom. Definiert, nicht ausgeführt. |

## Verhalten MIT/ OHNE TerraBlender

- **MIT TerraBlender für Forge 1.20.1**: Die optionale Java-Klimaregion ist aktiviert. Der Witchwood Forest *soll* als separates Biom in **neu generierten Overworld-Chunks** erscheinen. `/locate biome arsmagicalegacy:witchwood_forest` zum echten In-Game-Check. Die bloße Registrierbarkeit der Daten ist noch **kein Beweis**, dass das Biom in allen Weltgeneratoren oder mit allen Modpacks natürlicherweise spawnt. Das hängt auch von TerraBlender/anderen Weltgeneratoren ab.
- **OHNE TerraBlender**: Ars Magica kann weiterhin den Witchwood-Hain-Fallback aus v2.43 in normalen Forest-Chunks verwenden. Die separate Biome-JSON liegt im Datapack, wird aber ohne Noise-Injektion **nicht von sich aus natürlich ausgewählt**.
- **Bereits erkundete Chunks** werden durch die neue Weltgenerierung **nicht umgewandelt**. Nur neue Chunks; Backup beim Testen.

## Test-/Freigabestatus

**CP13 v2.54: 27 Forge-GameTest-Methoden im Main-Source-Set, 0 bestätigt ausgeführt.**

Die statischen Code-Gates `test_v252_cp13_forest_biome_source_gate.py` und `test_v254_cp13_witchwood_worldgen_source_gate.py` überprüfen registrierte JSON/Source-Verknüpfungen; sie ersetzen weder Forge-Kompilierung noch Spieltests. Der manuelle Integrationsworkflow enthält **v243–v254 in Versionsreihenfolge** und führt nach dem Gradle-Build `runGameTestServer` aus. Der GitHub Actions-Lauf wurde **nicht gestartet**; eine neue JAR existiert nicht.

### Echte Abnahme (Java 17, Forge 47.4.10)

```bash
python3 arsmagica-fixes/build_without_actions.py --reset-upstream --gametest
```

Nach erfolgreichem Build im Test-Minecraft-Client und frischer Testwelt:
1. Mit passender TerraBlender-1.20.1-JAR in `mods/`: `/locate biome arsmagicalegacy:witchwood_forest`; zum Ergebnis teleportieren, Witchwood-Baumzahl und Seltenheit checken, Wolf-/Dryad-Spawns beobachten. `/locate` allein validiert noch nicht ausreichende Spawnraten; neue Chunks verwenden.
2. `/execute in minecraft:overworld run locate biome arsmagicalegacy:witchwood_forest` nur nach erzeugter Overworld und vollständigem Mod-/Datapack-Start. Wasser-/Gras-/Laubfarben und gelegentliche Essence Lakes kontrollieren.
3. Test ohne TerraBlender mit gleicher Mod-JAR in neuer Welt: kein `NoClassDefFoundError`; Witchwood-Haine in gewöhnlichen Forest-Biomen weiterhin auffindbar.
4. Vanilla-Ores + existierende Chimerite/Vinteum/Topaz-Modifikatoren, Dryad, einzelne Saplings, Save-Reload und 2 Spieler im Modpack unter Belastung prüfen.

## CP13 weiterhin offen

- Original-Weltgen-Statistiken: exakte Häufigkeit aller 5 Blumen, 4/5 Ores, Moonstone-/Sunstone-Vorkommen, 1.10.2-Witchwood TreeHuge/Small-Geometrie und Fluid-See-Algorithmus.
- Gefährliche optionale Moonstone-Nachtmeteoriten, Schutz vor Grundstücks-/Claimschäden, Attraktor-Flicker und Fluganimation.
- Ursprüngliche Lost-Journal-Geschichten fehlen in der vom Nutzer gelieferten Original-JAR; aktuell vier klar markierte Ersatzfragmente.
- Ritual-/Dungeons und Loot-Progression im vollständigen Survival- und Multiplayer-Test.
- **Kein CP13 DONE**, solange Java17-/Forge-Build, tatsächliche GameTests und 2-Spieler-Abnahme nicht positiv sind.
