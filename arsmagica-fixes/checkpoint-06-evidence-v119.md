# 🔮 Ars Magica 2 Restoration — CP6 Evidenz v1.19

**Stand:** Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · `arsmagicalegacy` · `1.5.0-restored.119`  
**Basis:** Original-JAR `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.  
**Integrationsbranch:** `audit/arsmagica-v080-cp3-survival-acceptance`.

## Originalabgleich

Die historische JAR wurde mit `javap -c -p` ausgewertet:

- `TileEntityFlickerHabitat`, `ContainerFlickerHabitat`: **ein** Slot an (79,47) für Focus oder Jar; Stacklimit 1. Upgrade-Habitats nur Jar.
- `FlickerOperator*`: 13 echte Modus-IDs und `PowerPerOperation` samt `TimeBetweenOperation` (powered und, soweit definiert, unpowered). Lightning-Jar-Rabatte für ItemTransport, FelledOak, Fishing und Progeny.
- `TileEntityFlickerLure`: Redstone + 5%-Zufallschance, 20 Etherium je Flicker; Capture-Cycle 200 Ticks, Seiteninventare und leere Flicker Jars.
- `FlickerGenerationPool`: gewichtete Affinitäten `air:50, arcane:25, earth:50, ender:5, fire:50, ice:25, life:5, lightning:25, nature:25, water:50` (Summe 310).
- `EntityFlicker`, `ItemFlickerJar`: echte Fang-Entität und gespeicherte Affinität; leeres Jar wird zu befülltem Jar.
- `AMRecipes`: Flicker Jar `NWN / G G /  G`, mit Magic Wall (`W`), Goldnugget (`N`), farblosem Glaspane (`G`). Letzte Zeile wird für 3x3 rechts gepolstert (`" G "`).

## Neu ab v1.13 bis v1.19

| Version | Implementierte Java-/Ressourcenänderungen |
|---|---|
| v1.13 | Forge ItemStackHandler mit **1 Slot**, NBT-Speicherung, realer Focus-/Jar-Aufnahme, Capability-Lifecycle, Item-Drop bei Blockabbau und echte Fokus-Pflicht für Operator-Ticks |
| v1.14 | Registrierte `EclipseFlickerEntity`; echte Item-NBT-basierte Spieler-Fangaktion; registrierte Attribute und Clientrenderer; Lure mit Redstone, 5%, 20 Etherium, 10 historischen Spawngewichten und automatischem Capture aus echten Nachbarinventaren |
| v1.15 | Serverautorisierter `EclipseFlickerHabitatMenu`, Player-Slots + Shift-Click, Client-Screen, originale `FlickerHabitat.png`, originale erste Jar-Animationsframes mit geprüften SHA256 |
| v1.16 | Echtes originales Survival-Jar-Rezept; sieben zusätzliche Forge-GameTests |
| v1.17 | Leeres und gefülltes Jar haben NBT-abhängig verschiedene sichtbare Texturmodelle (Originalbilder); Jar, Focus, Habitat, Lure im Creative-Inventar |
| v1.18 | Originale **13 Operator-Tickintervalle**, Lightning-Affinitäts-Upgrades über echte gefüllte Jars der sechs Nachbar-Habitats, fünf zusätzliche GameTests und 33 Source-Checks |
| v1.19 | Alte und manipulierte Maschinen-NBT mit fehlendem, 0- oder übergrossen Handler verträglich geladen, validierter Slot 0 und echte Ein-Item-Grenze; verwaistes LIGHT wird serverseitig bereinigt; vier Migrationstests |

**Originalbilder:** Archiviert in `arsmagica-fixes/assets/original_flickerjar_bottle_frame0.b64`, `original_flickerjar_flicker_frame0.b64` und `original_flicker_habitat_gui.b64`. Das v1.15-Skript installiert reale PNGs und vergleicht SHA256. Das ist kein erfundenes Minecraft-Placeholder-Artwork.

## Sicherheits- und Bestandsregeln

- Habitat: ein einziger Focus **oder** Jar, niemals beide; nach Entfernen des Focus läuft kein Operator weiter. Kein Inventar-NBT darf den Slot-Count verändern.
- Flicker-Capture: nur ein tatsächlich aus der Forge-`IItemHandler`-Quelle entnommenes leeres Jar wird befüllt. Das echte Restitem wird rückeingefügt oder als tatsächlicher Rest-Drop zurückgegeben. Erst danach wird die reale Flicker-Entity entfernt.
- Spawn: Redstone-Signal, maximal 12 Flicker im lokalen Radius und tatsächlich abgebuchte 20 Etherium pro Spawnversuch. Die Lieferung der Spawn-Entity muss beim Live-Build gegengeprüft werden.
- Mobaffinität und befüllte Jars werden in Item-/Entity-NBT gespeichert.
- Getestete Quell-Logik deckt unter anderem Gegenstandsidentität, echte Speicher-Slots, Race-Sicherungen, geladene Chunks und Item-Mehrfachausgabe ab; abweichende fremde Handler bleiben ein Live-Integrationstest.

## Tests, Kompilierung und ehrlicher Status

| Testklasse | Forge GameTests **definiert** | Tatsächlich ausgeführt |
|---|---:|---:|
| EclipseCP6OriginalFlickerGameTests | 5 | 0 |
| EclipseCP6BaseHabitatGameTests | 4 | 0 |
| EclipseCP6JarHabitatGameTests | 7 | 0 |
| EclipseCP6TimingGameTests | 5 | 0 |
| EclipseCP6HabitatMigrationGameTests | 4 | 0 |
| **Gesamt CP6** | **25** | **0** |

Die beiden GitHub-Workflows führen in Reihenfolge v1.13 → v1.14 → v1.15 → v1.16 → v1.17 → v1.18 → v1.18b → `test_v118` → v1.19 → v1.19b → `test_v119` aus und bleiben **ausschliesslich** `workflow_dispatch`. Das spart Actions-Minuten, ersetzt jedoch weder `javac` noch `runGameTestServer`.

**Forge-Kompilierung aktuell nicht bestätigt. Keine CP6-GameTests gelaufen. Keine dedizierten Survival- oder zwei-Spieler-Tests. Keine JAR gebaut.** Deshalb bleibt CP6 im offiziellen Tracker auf **PARTIAL**, trotz der jetzt umfangreichen Source-Implementierung.

## Für den CP6-Abschluss weiterhin notwendig

1. Forge-47.4.10-/Java17-Kompilierung der gesamten Patchkette; tatsächliche 25 CP6-GameTests und ältere CP1–CP5-/CP4-Regressionen.
2. Originale 3D-Flicker-Darstellung/Animation und eigene Bewegungs-KI. **Der aktuelle Renderer verwendet übergangsweise die Vanilla-Bat-Implementierung**, die Entity ist aber separat registriert und fängt reale Jar-Items.
3. Vollständiges historisches Crystal-Marker-Input-/Output-Prioritätsnetz (ältere Port-Transportrouten über Conduits/Lures existieren, Original-Prioritäten noch nicht).
4. Upgrade-only-Habitat-Berechtigung, Affinitätswirkungen ausser Lightning, der originale Powered/Unpowered-Wechsel sämtlicher Operatoren sowie Keystone-/Redstone-Semantik.
5. Lure/Jar/Focus-Survivalablauf, vollständige Anti-Dupe-/Chunk-/Restart-Prüfung, dedizierter Server mit zwei Spielern.

**Kein CP6-DONE-Claim vor erfolgreichen Runtime-Nachweisen.** Die finale JAR kommt, wie vereinbart, erst ganz am Schluss des Gesamtprojekts.
