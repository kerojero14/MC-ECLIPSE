# CP4 — Quellcode-Abschluss & Übergabe für die spätere JAR (v0.97)

**Stand: 27. Oktober 2026** · Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · Mod-ID `arsmagicalegacy` · GitHub PR #48.

**Ausdrückliche Projektvorgabe:** Jetzt Quellcode fertigstellen, die JAR **erst am Ende** erstellen. GitHub-Actions-Kontingent vorübergehend ausgeschöpft. Daher *kein* ungeprüftes Build-Ergebnis und *keine* „Survival bestanden“-Behauptung.

Originalbeleg: `ArsMagica2-1.10.2-1.5.1-19.jar` mit SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. Folgende historische Klassen wurden über `javap -c -p` überprüft: `am2.blocks.tileentity.TileEntityManaBattery`, `TileEntityEssenceConduit`, `am2.blocks.BlockEssenceConduit`, `am2.models.ModelEssenceConduit`, `am2.blocks.render.TileEssenceConduitRenderer` sowie `am2.power.PowerNodePathfinder`.

## CP4-Implementierung — erledigte Quellcodearbeit

1. **Mana Battery:** echter Forge-Block und BlockEntity, 250.000 Etherium Kapazität, 1.000 Etherium/20 Ticks bei Redstone-Anforderung, keine negative oder überlaufende Gutschrift, genau eine gespeicherte Energieart zur Zeit, vorhandene Quellverbindungen und Ladung persistieren in NBT.
2. **Etherium Conduit:** echter platzierbarer Forge-Block und BlockEntity, Funkradius 10 Blöcke pro Kante, ausschließlich bereits geladene Chunks, keine kostenlose Energieerzeugung. Original-Grundrezept eingebaut.
3. **Echte Generatoren:** Obelisk (Neutral), Black Aurem (Dark), Celestial Prism (Light) als Capabilities; Verbrauch und Produktion werden dirty-markiert; `invalidateCaps()` und **`reviveCaps()`** sind nach Chunk-Unload beide korrekt behandelt. Obelisk-Inventar-Capability ebenfalls wiederhergestellt.
4. **Kristallschlüssel/Crystal Wrench:** serverseitige Verbindungsauswahl, Dimension im gespeicherten Item-NBT, maximale Bindestrecke 32 Blöcke, gespeicherte Quelle nur aus geladenem Chunk, Schutz vor ungültigen/alten Item-NBT-Daten, höchstens 128 Quellen pro Batterie/Altar.
5. **PowerNode-Graph:** der Code verwendet echte physische BlockEntities, keine unendlichen Global-/Cross-Dimension-Caches. Suche nur in geladenen Chunks, maximal 96 Relais, 8 Hops, 8.192 gesichtete BlockEntities pro Anfrage; bei Unsicherheit wird die Verbindung geschlossen und nie Energie erfunden.
6. **Historische gewichtete Pfadkosten:** Der Original-`PowerNodePathfinder` berechnet `g()` und `h()` aus der **quadrierten Entfernung** zwischen Knoten. v0.95 verwendet einen begrenzten Dijkstra-Suchlauf mit der **gleichen quadrierten Kantenkostenfunktion**, erlaubt nur echte Conduits und sortiert Batterie-Quellen nach günstigsten gewichteten Wegen. Der Algorithmus ist **nicht byteidentisch mit der 1.10.2-A*-Implementierung**, erzielt aber minimale Kosten auf dem geprüften Netzwerkgraphen.
7. **Faire Quellenprioritäten:** gleich gewichtete Generatoren wechseln sich in der Ladeverteilung ab; der Rotationscursor wird in der Batterie und beim Abbau im Item gespeichert. Pro Anfrage bleibt das globale Budget 1.000 Etherium, unabhängig von der Anzahl Quellen.
8. **Crafting-Altar:** bestehende Crystal-Wrench-Bindungen müssen bei Verfügbarkeit einen echten geladenen Conduit-Pfad haben; abgeschaltete/temporär ungeladene Bereiche entfernen persistierte Links nicht; kaputte Generatoren werden aus den aktiven Verbindungen ausgeschlossen.
9. **Batterie-Verkettung:** Eine aufgeladene Batterie kann eine zweite Batterie versorgen. Original-`TileEntityManaBattery.canProvidePower()` erlaubt das, während `canRelayPower()` falsch ist. Es wird ausschließlich wirklich gespeicherte Energie über `consume()`/`deposit()` übertragen.
10. **Original-Conduit-Redstone-Parität:** Original-JAR-`TileEntityEssenceConduit`: `canRequestPower() = !redstonePowered`, `canProvidePower() = false`, `canRelayPower() = true`, `getChargeRate() = 1`. v0.93 beseitigt den früheren Fehler: **Redstone sperrt nicht mehr die Durchleitung**, sondern nur die Eigenanforderung. Die früher fälschlich gegenteiligen v0.88-/v0.91-GameTests wurden im Quellcode entsprechend korrigiert.
11. **3D-Renderer und Orientierung:** Fünf Original-Modellbauteile exakt entsprechend `ModelEssenceConduit` (Base 12×2×12, Pedestal 8×5×8, Crystal 4×4×4 und zwei 1×7×1-Elemente). Echter clientseitig registrierter Forge-`BlockEntityRenderer` mit auf drei Achsen rotierendem Kristall und sechs Ausrichtungen; statisches 3D-Modell im Item-Inventar.
12. **Zwei originale vollständige 64×32-TESR-Texturatlanten:** aus der Benutzer-JAR extrahiert und **byteidentisch per Git-Blob-Hash** verifiziert; der v0.97-Python-Installer überprüft den SHA256 der PNGs vor dem Schreiben. Im 3D-Renderer werden die ganzen Atlanten verwendet, nicht mehr nur die früheren 16×16-Ausschnitte.
13. **Automation/UI:** historischer Batterie-Comparator 0–15, Aktualisierung bei Ladung und Verbrauch, Actionbar-Status von Batterie und Conduit, Item-Drop-NBT mit Ladung, Links und Verteilungsposition.
14. **Forge-Testbestand:** Insgesamt **39 neu definierte CP4-Forge-GameTests** über zwölf Java-Klassen und zusätzliche Python-Regressionsprüfungen. `test_v096_cp4_source_completion.py` und `test_v097_cp4_final_source_gate.py` zählen und prüfen die registrierten Klassen, Ressourcen und Testmethoden.

### Integrität der beiden vollständigen Original-Atlanten

| 64×32-Atlas | Original-JAR SHA256 | Git-Quelldatei |
|---|---|---|
| `essenceConduit.png` | `7cc75badbf2e15caa16d2fb7b22679054554d95f7c08bef78208f3161aa7add2` | `arsmagica-fixes/assets/original_essenceConduit_64x32.b64` |
| `essenceConduitUnpowered.png` | `c025e981a3a19cbb115a38bcea8222dd35b4f56dca78cb1d8bf3360c901f36a8` | `arsmagica-fixes/assets/original_essenceConduitUnpowered_64x32.b64` |

Die Git-Blob-SHA1-Werte der gespeicherten Base64-Daten stimmen jeweils mit dem aus der lokalen Original-JAR gebildeten Base64-Quelldatentext **inklusive Zeilenumbruch** exakt überein.

### Definierte CP4-Forge-Testfälle (noch NICHT ausgeführt)

| Version | Testfälle |
|---|---:|
| 0.82: Batterie-Kapazität, NBT, Transfer, Redstone | 4 |
| 0.85: Generator-NBT und Capability-Abmeldung | 4 |
| 0.86: Überlauf und Obelisk-Freigabe | 2 |
| 0.87: Gesamtbudget, Routing, NBT-Manipulation | 6 |
| 0.88: Relais-Status und direkter Pfad | 2 |
| 0.89: Altar-Bindungen und Capability-Lebenszyklus | 3 |
| 0.90: Prioritäten, Fairness-Cursor | 3 |
| 0.91: sichtbare Redstone-Blockstates | 2 |
| 0.92: Batterie-Comparator | 3 |
| 0.93: Original-Conduit-Redstone und sechs Ausrichtungen | 3 |
| 0.95: historische quadrierte Routen-Gewichtung | 3 |
| 0.96: Generator-Revive und Batteriekette | 4 |
| **Gesamt** | **39** |

## CP4-Abschlussentscheidung

**Quellcode-Implementierungsumfang: ABGESCHLOSSEN als v0.97 Release-Kandidat.**

**Gesamter CP4-Checkpoint nach strenger Projektdefinition: RUNTIME-PENDING**, solange nicht Folgendes tatsächlich mit Forge durchgelaufen ist:

- Gradle/Java17-Compile und Ressourcenregistrierung erfolgreich;
- alle 39 neuen CP4-GameTests sowie die vorherigen CP1–CP3-Pflichttests grün;
- tatsächlicher Client mit allen sechs Conduit-Ausrichtungen, originalem UV-Atlas und laufendem Crystal-Renderer erfolgreich;
- dedizierter Server, geladenes/entladenes Chunk und zweiter JVM-Neustart mit originalen Energie-Salden;
- Survival-Test eines echten Altarrezepts über Obelisk → Conduit → Batterie → Altar, mit zwei Spielern und keinem doppelten/spurlos verschwundenen Etherium.

**Keine JAR erstellt.** Automatische GitHub-Actions-Auslösung (`push`/`pull_request`) in beiden Ars-Magica-Workflows **absichtlich pausiert**, nur `workflow_dispatch` bleibt aktiv. Zum gemeinsamen finalen Build `arsmagica-fixes/build_without_actions.py --gametest` in Codespaces/WSL oder die manuellen GitHub-Workflows benutzen. Falls der erste echte Java17-Build Compiler- oder Laufzeitprobleme findet, diese zuerst beheben, bevor CP4 endgültig als `DONE` markiert wird.

**Nächster Entwicklungsbereich:** CP5, nicht eine vorgetäuschte ungetestete CP4-JAR.
