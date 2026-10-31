# CP14 – Original-GUI, dynamische Modelle, Sounds – v2.67 Phase 1

**Datum:** 30. Oktober 2026  
**Minecraft:** 1.20.1 · Forge 47.4.10 · Java 17  
**Repository:** `kerojero14/MC-ECLIPSE`  
**Branch:** `audit/arsmagica-v080-cp3-survival-acceptance`  
**Original-Referenz:** Benutzer-JAR `ArsMagica2-1.10.2-1.5.1-19.jar` (SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`).

**Status: CP14 PARTIAL – SOURCE v2.67; KEINE Java17-Forge-Kompilierung, KEINE erfolgreichen Client- und GameTests.**

## Asset-Basis: Original gegen bestehende Portierung

Die vom Benutzer gelieferte Original-JAR enthält **1.047 PNG-Grafiken**, davon überwiegend unter `assets/arsmagica2`, sowie **110 OGG-Audios**. In der 1.20.1-Upstream-Quelle wurden bereits **78 OGG-Audios** und **10 Guardian-Geo-Modelle** gefunden. Diese Bestände überlappen, ohne automatisch 1:1 kompatible Event-Semantik zu garantieren; die Differenz 110–78 ist deshalb **nicht** gleichbedeutend mit genau 32 fehlenden Sound-Events.

Schon vor CP14 als **exakte Original-PNGs** portiert: `textures/gui/crystal_marker.png` (CP12 v230), `flicker_habitat.png` (CP6), `seer_stone.png` (CP8). Diese Assets wurden bewusst nicht neu registriert oder überschrieben.

## Neue CP14-Implementierung

| Patch | Echte Implementierung | 1:1-Status |
| --- | --- | --- |
| **v2.63** `v263_cp14_astral_gui_and_block_texture.py` | Astral-Barrier-Screen ersetzt die falsche Vanilla-54-Slot-Kistenoberfläche durch `textures/gui/astral_barrier.png`, zeigt Live-Ward-Status + Fokus-Radius, behält Original-3-Rune-/1-Fokus- und Spieler-Slots. Eigene 16×16-arkane Blocktextur statt Crying Obsidian. Erzeugt eigenständige transparente 256×256-Textur ohne neue Bibliotheken oder Netzdownload. | Wenn `AM2_ORIGINAL_JAR` auf die **verifizierte Original-JAR** verweist: das Original `astralBarrierGui.png` wird bytegenau portiert (SHA-256 `512869ab9fb2f7f39445cbb2b9741e581e9f916cc6df7edbe61e1fb0153e5e4e`); ansonsten **deutlich als Ersatzgrafik markierte** generierte Textur. |
| **v2.64** `v264_cp14_machine_sound_events.py` | Registriert drei Forge-1.20.1-`SoundEvent`s: `block.astral_barrier.activate`, `block.astral_barrier.reject`, `block.everstone.reconstruct`. Astral-Barriere gibt serverseitig Aktivierungs-/Teleportabwehr-Sound aus; Everstone bei tatsächlicher Wiederherstellung. `sounds.json` verwendet im CI-Build gültige Aliase bereits vorhandener 1.20.1-ArsMagica-Soundereignisse; keine toten Dateipfade. Bei `AM2_ORIGINAL_JAR` stattdessen echte Original-OGGs `misc/gateway/open`, `spell/rune/cast`, `misc/reconstructor/complete` extrahieren und registrieren. | Originale 3 OGGs nur bei installiertem Original-JAR, sonst echte moderne Sound-Aliase; beide Soundquellen in `cp14_v264_sound_evidence.json` dokumentiert. |
| **v2.65** `v265_cp14_everstone_dynamic_facade_renderer.py` | Implementiert **wirklichen Minecraft-1.20.1-`BlockEntityRenderer`** für die CP12-Everstone-Tarnung: sichere gespeicherte Facade-BlockStates als echte baked BlockModels rendern, den alten Everstone-Würfel nur bei vorhandener Facade via `RenderShape.INVISIBLE` ausblenden (kein Z-Fighting). Client-Renderer in `ClientInit` angemeldet; Collisions/Redstone/Survival-Behandlung unverändert serverseitig. | Reales dynamisches 3D-Modell der gewählten Facade. Phasing-Transparenz und Shader-Optik bleiben offen. |
| **v2.66** `v266_cp14_machine_gui_original_backdrops.py` | Fünf weitere GUI-Backdrops: **Magician's Workbench**, **Calefactor**, **Arcane Deconstructor**, **Armor Imbuer**, **Essence Refiner**. Fügt Texturen unter bereits funktionsfähige Server-Menu-Slots, Live-Fortschrittsanzeigen und echte Workbench-/Armor-Buttons, ohne Container-/C2S-Protokoll zu ändern. 256×256-PNGs, 256×242/176×166/176×198 Bildschirmgrößen unverändert. | Exakte Originaldateien `magicians_workbench.png`, `calefactorGui.png`, `deconstruction_table_GUI.png`, `ArmorUpgradeGUI.png`, `essenceExtractorGui_2.png` **nur** mit verifizierter `AM2_ORIGINAL_JAR`; sonst eigene generierte Arcane-Fallback-Hintergründe, **kein** falscher 1:1-Anspruch. |
| **v2.67** `v267_cp14_visual_sound_gametests.py` | Fünf neue Forge-GameTest-Methoden in `src/main/java`: Astral-Sound-Registry, Everstone-Sound-Registry, Originalzustand ohne Facade, `RenderShape.INVISIBLE` mit Facade, originale Astral-3-Ghost-/1-Fokus-Inventarstruktur. | **5/5 Tests definiert; 0 ausgeführt.** Dedizierter GameTestServer kann GUI-Pixelalignment NICHT prüfen; Client-Screenshots/Real-Play weiter zwingend. |

Ein zusätzliches striktes Asset-/Source-Gate `test_v267_cp14_visual_sound_source_gate.py` kontrolliert unter anderem 256×256-PNGs, echte oder vorhandene referenzierte Sound-Events, die vorhandenen originalen Seer-/Flicker-/CrystalMarker-GUIs, dedizierte Everstone-BER-Registry und die fünf Testmethoden. Die Workflow-Stufe prüft Skript-Syntax via `python3 -m py_compile`, wendet v263–v267 an und führt den Gate vor dem Forge-Gradle-Build aus. **Workflow hier nicht gestartet.**

## Sofort verfügbares Original-Client-Ressourcenpaket (separater Download)

Das Script `arsmagica-fixes/build_cp14_original_resourcepack.py` wurde separat in GitHub committet; es ist **kein Patch-Chain-Schritt**. Es nimmt nur das benutzereigene Original-JAR mit passendem SHA-256 und erzeugt eine Minecraft-1.20.1-Ressourcenpaket-ZIP (`pack_format=15`).

Aus der vom Benutzer in dieser Session tatsächlich verfügbaren Original-JAR wurde zusätzlich eine Ressourcenpaket-ZIP erzeugt, die folgende **echte Originalbytes** enthält:

- **9 exakte GUI-PNGs:** Astral Barrier, Magician's Workbench, Calefactor, Arcane Deconstructor, Armor Imbuer, Essence Refiner, Crystal Marker, Flicker Habitat, Seer Stone.
- **3 exakte OGGs:** Gateway/Open, Rune/Cast und Reconstructor/Complete; über `sounds.json` für die drei neuen Forge-Soundevents registriert, mit `replace:true`, ohne andere Modsounds zu überschreiben.
- `pack.mcmeta`, `README_CP14.txt` und SHA-256-Manifest der kopierten Ressourcen.

**Wichtig:** Die ZIP ist ein **Client-Ressourcenpaket**, **keine spielbare Forge-Mod-JAR**. Erst mit einer erfolgreichen CP14-Mod-JAR funktioniert der neue SoundEvent-/GUI-Wiring-Code vollständig. Resourcepack im Minecraft-1.20.1-Ordner `resourcepacks/` ablegen und im Client über den anderen Ars-Magica-Paketen aktivieren.

## Release-Gates und offene CP14-Arbeiten

1. Java17-ForgeGradle-Build / Reobfuscation, Laden des dedizierten Servers, wirklich **5 grüne CP14-GameTests** und Regressionstests CP1–CP13.
2. **Client-Visuelle Abnahme**: sechs neue GUI-Texturen mit Bildschirmskalierung, Slot-Alignment, Maus- und Ghost-Rune-Klicks, echten Rendering-Bugs; Test mit und ohne optionalem Resourcepack.
3. **Original-HUD, Oculus & Inscription, SpellBook, Rift-Storage**: bestehende 1.20.1-Screens mit 1.10.2-GUI/Overlay-Semantik vergleichen; nicht blind überschreiben.
4. **110 OGG-Originalsound-Semantik** vollständiger MIDI/OGG-Matrix-Abgleich gegen bestehende 1.20.1-70-SoundEvent-Registry, Boss-/Zauber-/Ritual-Audio inklusive Umgebungslautstärke, Loop-Start/Stop.
5. **Modelle, Animationen und Particle-Fidelity**: originale Guardian-/Flicker-/Broom-/Air-Sled-/Astral-Modelle und Phasen sowie dynamischer Everstone-Phasing-Effekt; aktuelle 10 moderne Guardian Geo-Assets sind nicht gleichbedeutend mit 1:1 Animationen.
6. Modpack-, Ressourcenpaket- und 2-Spieler-Multiplayer-Kompatibilität, Save-/Reload und Stabilitätsabnahme. Vorher darf CP14 nicht als `DONE` deklariert werden.

### Lokal exakte Original-Assets direkt in die Mod statt als Ressourcenpaket übernehmen

```bash
export AM2_ORIGINAL_JAR="/pfad/zu/ArsMagica2-1.10.2-1.5.1-19.jar"
python3 arsmagica-fixes/build_without_actions.py --reset-upstream --gametest
```

Das funktioniert nur, wenn der lokale Runner die Umgebungsvariable weitergibt; dies ist über den Runner vor dem Build zu verifizieren. Ohne `AM2_ORIGINAL_JAR` bleibt CI absichtlich bei den markierten Fallbacks.

**Abnahmeentscheidung:** CP14 **gestartet / Source-Milestone v2.67**, nicht `DONE`; 0 GameTests nachweislich ausgeführt, keine geprüfte spielbare JAR.
