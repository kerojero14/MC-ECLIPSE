# Päckchen 4 – CP13 Weltgenerierung – Quellcodefortschritt v3.02

**31. Oktober 2026** · Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · Mod-ID `arsmagicalegacy`

**Status: CP13 SOURCE-CANDIDATE v3.02; BUILD, GAMETESTS UND ORIGINALPARITÄT NICHT BESTÄTIGT.** Die Benutzeranweisung bleibt: alle vollständigen Minecraft-GameTests erst mit der finalen JAR in CP15. Der Patch ist im GitHub-Workflow eingebunden, aber auf dem kompletten Forge-Upstream noch nicht ausgeführt.

## Was bereits da ist – v2.43 bis v2.62

- Historische Vinteum-, Chimerite- und Blue-Topaz-Erzadern (Adergrößen, Versuchszahlen und Höhenbereiche), fünf Originalblumen, einzelne/große Witchwood-Bäume und Waldhaine
- Eigenes Witchwood-Forest-Biom, optionale TerraBlender-Klimaregion und Wolf-/Dryad-Spawns
- 1/25 kleine 2×2 Liquid-Essence-Pools und große Essence Lakes im Witchwood Forest
- Mondstein-Nachtmeteoriten mit Betreiber-Opt-in (standardmäßig OFF), historischer Level-/Zeit-/Cooldown-Logik und Moonstone-Attractor (10 Etherium/100 Ticks; 128 Block Reichweite)
- Vier sammelbare Lost-Journal-Fragmente mit funktionalem Buch-Reader; Texte **eigene Ersatzprosa, nicht original**
- 42 bestehende CP13 Forge-GameTests definiert, bislang nicht ausgeführt

## Neue tatsächliche Quellcodeänderung v3.00

**Historische Lücke geschlossen (Quellcode): Aum-Verzierung um seltene riesige Witchwood-Bäume.** Aus der benutzerbereitgestellten `ArsMagica2-1.10.2-1.5.1-19.jar` wurde über `javap -c -p` direkt belegt:

- `am2.world.AM2WorldDecorator.generateTree`: Wenn `WitchwoodTreeHuge.generate(...)` TRUE liefert, wird danach `AM2FlowerGen(aum).generate(...)` ausgeführt.
- `am2.world.AM2FlowerGen.generate`: genau **64** Versuche; X/Z-Versatz `nextInt(8)-nextInt(8)`, Y-Versatz `nextInt(4)-nextInt(4)`.
- Die separate rare Tree-Bedingung beträgt weiterhin **1 von 35** Chunk-Generierungsversuchen.

`v300_cp13_rare_witchwood_aum_dressing.py` fügt dafür `EclipseRareWitchwoodAumFeature.java` als echtes `Feature<NoneFeatureConfiguration>` hinzu. Es registriert **genau einen neuen Feature-Typ**, verweist auf das **bereits existierende** riesige `witchwood_tree`-ConfiguredFeature, ruft dessen tatsächliche Platzierung auf und setzt nur bei Erfolg die Aum-Versuche fort. Die Pflanze stammt aus der bestehenden `AMBlocks.AUM`-Registry, keine doppelte Blumen- oder Baumregistrierung.

Die bestehende `witchwood_rare_giant`-PlacedFeature (Rarity 35, Overworld-Biome-Modifier) verweist nun auf die neue `witchwood_rare_giant_dressed`-ConfiguredFeature. Die normale `witchwood_grove`, das Witchwood-Forest-Biom und das Wachstum aus einzelnen bzw. vier Saplings werden **nicht verändert**.

**Bewusste Modernisierungs-Abweichung:** Zusätzlich zum Original-Survival-Check bleibt jede Aum-Platzierung innerhalb desselben 16×16-Weltgenerierungs-Chunks und achtet auf leere Luft, gültigen Pflanzuntergrund und vorhandene BlockEntities. So wird angrenzendes Chunkloading möglichst vermieden. Dadurch können einzelne historische Blütenversuche an Chunkgrenzen entfallen. Dies ist keine Behauptung perfekter 1:1-Worldgen-Verteilung.

## v3.01–v3.02 – drei neue Forge-GameTests und Quellcode-Gate

`v301_cp13_witchwood_aum_gametests.py` definiert **drei echte Forge-GameTest-Methoden** in `src/main/java`:
1. Neues dekoriertes Witchwood-ConfiguredFeature ist in der echten Runtime-Registry vorhanden und nutzt die richtige Feature-Klasse.
2. Seltene Riesen, Hainbäume und normale Witchwood-Forest-Trees bleiben als drei eigene Features registriert.
3. Echte Aum-Pflanzen können auf Gras unter Vanilla/Forge-Survival-Regeln bestehen.

`v302_cp13_paket4_worldgen_source_gate.py` prüft statisch v3.00-v3.01, die 1/35-Rarity, 64 Originalversuche, historische XYZ-Versatzbereiche, unveränderte alte Baum-Features, direkte Aum-Blockregistrierung, **insgesamt 45 CP13-GameTest-Methoden in Forge-Main**, sowie die weiterhin vorhandene v2.62-Quellcode-Evidenz. Report: `cp13_v302_paket4_source_evidence.json`. Kein Source-Gate ersetzt eine Forge- oder echte Worldgen-Abnahme.

## CP13 verbleibende Original-/Testlücken für CP15

- Java17-ForgeGradle-Kompilierung der gesamten langen Patchkette bis v3.02, komplette 45 CP13-GameTests auf Dedicated GameTestServer, und neue Chunks mit verschiedenen Seeds
- Witchwood-Grove, Aum-Dekorierung und tatsächliche Erz-/Blumen-/Seen-/Meteor-Spawnverteilung in Realwelten und nach Serverneustart; optional mit und ohne TerraBlender
- Modpack-Grief-/Claims-Interaktion der standardmäßig deaktivierten Moonstone-Meteoriten; Flugentity/Animation nicht originalgetreu
- Originale Dungeon-/Sonderstrukturen und fehlende historische Lost-Journal-Story-Texte (nicht aus der Nutzer-JAR verfügbar); keine Platzhalter als historische Originale deklarieren
- Zwei-Spieler-Survival/Multiplayer, Weltupgrade, save/reload, allgemeine Modpack-Konflikte

**Nächste Roadmap-Phase:** CP15 vollständige technische Release-Validierung mit `build_without_actions.py --gametest`, vorher unbedingt `AM2_ORIGINAL_JAR` auf die SHA-verifizierte Nutzer-JAR setzen, damit alle 110 historischen Audiodateien in der finalen Mod-JAR landen.

**Keine finale v3.02-JAR hergestellt oder gespielt.**
