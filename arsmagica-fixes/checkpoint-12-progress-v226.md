# CP12 – Source-Meilenstein v2.26 (30. Oktober 2026)

**Status: TEILWEISE IMPLEMENTIERT; KEINE BUILD-/GAMETEST-/SURVIVAL-FREIGABE.**  
Zielplattform Minecraft 1.20.1 / Forge 47.4.10 / Java 17. GitHub-Branch `audit/arsmagica-v080-cp3-survival-acceptance`. Keine GitHub Actions gestartet.

## Tatsächlich hinzugekommen gegenüber v2.22

| Patch | Inhalt | Grenze |
| --- | --- | --- |
| v223 | **Echter Everstone** als Block, BlockEntity und Item: ORIGINAL-16x16-PNG aus der bereitgestellten 1.10.2-JAR; bis zu 26 Nachbarn je Block, aus direkten Redstone-Wurzeln berechnete Aktivierung, persistenter `reconstructTimer`, veränderte Kollision und gespeicherte Block-Fassade | 100-Tick-Rekonstruktion ist ein Port-Default, noch nicht mit historischem AMConfig-Wert abgeglichen. Netzsuche auf 2048 geladene Blöcke begrenzt; Fassaden-Spezialrenderer noch nicht da |
| v224 | Fünf Java-Forge-GameTests: Registrierung, Fassade nach NBT-Reload, direkte Redstone-Phase, diagonale Nachbarkette, Rekonstruktion | Definiert, **nicht ausgeführt** |
| v225 | **Crystal Marker** als einzelner Original-ID-Block mit allen **9 NBT-Subtypen** (0 Import, 1 Export, 2 Like Export, 3 Set Export, 4 Regulate Export, 5 Regulate Multi, 6 Set Import, 7 Final, 8 Spell Export), 9 physischen Filterplätzen bei Typ 3–6, 0–9 Prioritäten und servergebundener Crystal-Wrench-Link zum Flicker-Habitat (max. 20 Blöcke, ohne Fremd-Dimension und ohne Chunk-Loading) | Die neun historischen Operatoren/Item-Flüsse und Spell Export sind **noch nicht integriert**. Kein originales GUI / Rezept, Blockmodell vorläufig |
| v226 | Crystal-Marker-Survival-Drops bewahren Subtyp, vier weitere Forge-GameTests; zusätzlicher statischer Quellcode-Prüfer | Definiert, **nicht ausgeführt** |

**Korrektur des alten CP12-Reports:** Seer Stone (5-Slot / Foci / Rune / Redstone / Menü) ist bereits in **CP8 v1.60–v1.66** als Quellcode portiert, wird nicht doppelt registriert. Seine Netzwerk- und Laufzeitabnahme bleibt ausstehend.

## Aktuell im Branch als Quellcode erfasst

- Air Sled (v216, v218, v222)
- Magic Broom (v217–218 und negative Tests v222)
- Slipstream Generator (v219–220)
- Seer Stone aus CP8 (nicht doppelt erfasst)
- Everstone (v223)
- Crystal-Marker-Grundlagen (v225–226)

**GameTests insgesamt: 20 in CP12 definiert (8+3+5+4), 0 in einem Forge GameTestServer ausgeführt.**
Ein Build unter Java 17 und Forge 47.4.10 wurde in dieser Arbeitssitzung nicht ausgeführt. Die v223–v226-Patches und die source-only Prüfungen sind in den manuellen Integrationsworkflow aufgenommen; der lokale Runner liest die Workflow-Schritte automatisch. Der statische Prüfbericht darf keinesfalls als GameTest-Pass gelesen werden.

## Echte CP12-Blocker vor `DONE`

1. Crystal-Marker-Operatoren für alle neun Typen tatsächlich an Flicker-Habitats koppeln, einschließlich der Import-/Export-/Regulate-/Set-/Like-/Final-Semantik sowie Spell Export, reale GUI und Survival-Rezepte.
2. Slipstream an das gesamte CP4-Etherium-Netz (statt nur benachbarter IEtheriumProvider) anschließen; gleichzeitig korrekte Mehrspieler-Abrechnung über mehrere Quellen bestätigen.
3. Everstone: Facade-Block-Rendering und originaler Konfigurations-Rekonstruktionswert; 3D-/SFX-Fidelity CP14 separat.
4. Historischen Dimensionstransfer gegenüber den bereits portierten CP7-Keystone/Portal-Mechaniken abgleichen, keine Duplikatportale.
5. Die gesamte Python-Patchkette auf dem Forge-Upstream wirklich anwenden, Java-17-Kompilierung und alle 20 CP12-GameTests ausführen; Air-Sled-Fahrt und Magic-Broom-Fracht im Survival-Zwei-Spieler-Betrieb und nach Serverneustart prüfen.

**Freigabeentscheidung: CP12 bleibt PARTIAL. Kein belegter spielbarer v2.26-Mod-JAR-Release.**

### Lokaler reproduzierbarer Build

```bash
python3 arsmagica-fixes/build_without_actions.py --reset-upstream --gametest
```

Die Build-Umgebung benötigt Java 17, einen vollständigen GitHub-Checkout einschließlich Quell-ZIP sowie Netzwerkzugriff für ForgeGradle; die lokale Entwicklungsumgebung dieser Session kann GitHub nicht per Git klonen und keine Forge-Dependencies laden.
