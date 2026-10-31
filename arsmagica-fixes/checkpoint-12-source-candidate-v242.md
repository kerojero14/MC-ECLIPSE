# CP12 – v2.42 Source-Candidate / technische Abnahme offen

**Datum:** 30.10.2026  
**GitHub-Branch:** `audit/arsmagica-v080-cp3-survival-acceptance`  
**Ziel:** Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · `arsmagicalegacy`  
**Original-JAR (lokal tatsächlich vorhanden):** `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

## Ergebnis

**CP12-Quellcode-Kandidat v2.42 liegt vollständig als GitHub-Patchreihe vor. Nach den Projektregeln ist CP12 ausdrücklich noch NICHT `DONE`, da ForgeBuild/GameTests/2-Spieler-Survival-Test unbestätigt sind. Kein neuer Release-JAR wurde erzeugt.**

Die 27 CP12-Implementierungs-Patches v216–v242 wurden per GitHub-Dateiliste mit dem manuellen Integrationsworkflow abgeglichen: **27 aufgeführte Ausführungsschritte, keine doppelten Einträge und keine fehlenden GitHub-Skriptdateien**. Die zusätzliche Python-Syntaxprüfung und source-only Acceptance-Gates sind in der Workflow-Stufe eingetragen; **ihre Ausführung auf dem zusammengeführten Upstream ist nicht belegt**.

### Abschlusspatches der aktuellen Runde

| Patch | Tatsächlicher Quellcode | Originalreferenz / Abnahme |
|---|---|---|
| v2.32 | 9 Marker-Rezepte (je NBT-Typ) + 6 Dye-Konversionen. Forge 1.20.1 `nbt`-Result und `forge:partial_nbt` verhindern falsche Typ-Upgrades | Original `am2.defs.AMRecipes` |
| v2.33 | Entfernung des fehlerhaften, statischen `Block.getDrops`-Overrides aus v226; Vanilla `copy_state`-Loot mit `BlockStateTag` und korrekter Item-Platzierung | Forge/Minecraft 1.20.1 API-Anpassung |
| v2.34 | 600-Tick-Scan und 100-Tick-Neuberechnung der Spell-Export-Filter anhand real aktiver Crafting-Altars und `IngredientSpellIngredient`; nur geladene Chunks | Original `TileEntityCrystalMarkerSpellExport` |
| v2.35 | 4 zusätzliche Spell-Export-Forge-GameTests definiert | *nicht ausgeführt* |
| v2.36 | Everstone-Rücksetzung **180 Ticks**, nicht zuvor vermutete 100; Testdauer angepasst | Original `AMConfig.EverstoneRepairRate` `sipush 180` |
| v2.37 | Slipstream: Etherium-Quellen über echten CP4-Conduit-Pathfinder, nach Kosten sortierte Netzwerkquellen, 20-Tick-Caching, keine Chunkgenerierung; ursprüngliche 0,25/Spieler/Tick-Abrechnung erhalten | Port des bestehenden CP4-Energiegraphen |
| v2.38 | 5 weitere Forge-GameTests: Everstone-Konfig, Slipstream-Graph/kein Gratisstrom, Marker-NBT-Ergebnis und 6 Farbumwandlungen | *nicht ausgeführt* |
| v2.39 | 41 bisherige CP12-GameTests aus `src/test/java` nach `src/main/java` verschoben, damit Forge-GameTestServer die `@GameTestHolder`-Klassen erreichen kann | Vorher nur definiert, nicht serverseitig ladbar |
| v2.40 | **Astral Barrier** erstmals als reale Block/BlockEntity/Item/Menu/Event-Kette: 4 Slots (1 Focus, 3 Ghost-Runen), Focus-Radien 5/10/15, Redstone + 0,35 Etherium pro Radius/Tick, serverseitige Teleportblockade, DARK 50 Kosten für 5 Magieschaden, Originalrezept `WVW/E E/WVW` | Original `TileEntityAstralBarrier`, `ContainerAstralBarrier`, `PotionEffectHandler`, `AMRecipes`. Exakter Astral-3D-Renderer CP14 |
| v2.41 | 5 zusätzliche Forge-GameTests für Astral Barrier, insgesamt **46 CP12-GameTest-Methoden** im Forge-Main-Quellcode | *nicht ausgeführt* |
| v2.42 | Reparatur des nicht mehr existierenden alten `EnderTeleportEvent`: tatsächliche Forge-47-Events `EntityTeleportEvent.EnderPearl` und `EntityTeleportEvent.EnderEntity` | Forge 47 (Minecraft 1.20.1) API |

### CP12-Roadmap-Abdeckung als SOURCE

- **Air Sled:** v216/v218/v222, realer Rideable Entity-Port samt Air-Guardian-Drop.
- **Magic Broom:** v217–v218/v222, zehn Slots und reale Chest-Deposit-Kette.
- **Slipstream:** v219–v220, v237, 50-Block-Aufwind und physischer CP4-Etheriumprovider.
- **Crystal Marker:** v225–v235, neun Typen, Originalrezepte, Runes/Filter/GUI, CP6-Flicker-Transport, Arcane-Batch, Spell Export.
- **Everstone:** v223/v224/v236, Redstone-Phasen- und Rekonstruktionsnetzwerk mit originaler 180-Tick-Vorgabe.
- **Astral Barrier:** v240–v242, Focus + Ghost-Rune-Menü und Ender-Teleport-Sperre gegen realen Etherium-Verbrauch.
- **Seer Stone:** bereits CP8 v160–v166, **keine Doppelregistrierung**.
- **Inert Spawner:** bereits CP10 v196, **keine Doppelregistrierung**.
- **Keystone/Teleport-/Cross-Dimension-Rechte:** CP7; doppelte Portalregistrierung in CP12 bewusst vermieden.

### Unvermeidbare Runtime-Freigabeblocker

1. **Kein Java 17 / ForgeGradle in dieser Container-Session:** lokal `java -version` = Java 21; GitHub-Clone über `git ls-remote` scheitert am DNS/Netzzugriff. Daher nicht möglich, die gesamte Patchkette auf dem upstream auszuführen.
2. **0/46 neue CP12-GameTests nachweislich gelaufen**, selbst wenn die Java-Klassen nun im richtigen Source-Set liegen. Früher erfolgreiche GameTests von anderen Versionsständen gelten nicht als CP12-Abnahme.
3. Kein Multiplayer-/Survival- und Server-Neustart-Test für Air Sled, Broom, Crystal Marker, Slipstream, Astral Barrier oder Cross-Dimension-Rechte. Keine nachgewiesene Forge-Kompilierung. Kein spielbares v2.42-JAR.
4. Sichtbare Fidelity-Arbeit (Astral-GUI-Modell/Partikel, Everstone-Facade-Render, originaler Sound-/Tex-Abgleich) ist Teil von **CP14**, sollte nicht fälschlich als bereits erledigt gelten.

### Reproduzierbarer Abschluss-Test unter Java 17

```bash
# Im vollständig geklonten MC-ECLIPSE-Repository:
python3 arsmagica-fixes/build_without_actions.py --reset-upstream --gametest
```

Der lokale Runner benutzt den aktualisierten Integrationsworkflow, führt den `ForgeGradle build` aus, prüft die JAR und startet mit `--gametest` den Forge `runGameTestServer`. **Erst ein grüner Build, tatsächlich grüne GameTests und die anschließende reale Survival-/2-Spieler-Abnahme erlauben im Projekt-Tracker den Zustand `DONE`.** Ohne diesen Nachweis bleibt die korrekte Bezeichnung: **CP12 SOURCE-CANDIDATE v2.42 – Runtime-Abnahme offen**.
