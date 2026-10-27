# CP5 – Die sechs Originalmaschinen: Essence Refiner v0.98

**Datum:** 27.10.2026 · **Ziel:** Minecraft 1.20.1, Forge 47.4.10, Java 17 · **Mod-ID:** `arsmagicalegacy` · **PR:** #48.

**Originalreferenz:** `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. Original-Java-Bytecode: `am2.api.recipes.RecipesEssenceRefiner.InitRecipes()`, `am2.blocks.tileentities.TileEntityEssenceRefiner`, `am2.defs.AMRecipes`. Originalbelege in lokalen `cp5_RecipesEssenceRefiner_bytecode.txt`, `cp5_TileEntityEssenceRefiner_bytecode.txt` und `cp5_AMRecipes_bytecode.txt`.

## 1/6 Maschinen – Essence Refiner: implementierter Quellcode

**v098a:** Aus Original-1.10.2-Bytecode **alle 25 in ihrer Reihenfolge** maschinellen Rezepte extrahiert: 19 Affinity-Essence-Varianten, 1 Base Essence Core, 1 High Essence Core, 2 Pure Essence Core, 2 Deficit Crystal. Es sind **echte matchbare Java-Rezepte**, nicht bloß Wiki-Texte oder JSON-Registrierungen. Die Java-Maschine greift auf exakt diese Rezeptobjekte zu. `src/main/generated/data/arsmagicalegacy/machine_recipes/essence_refiner.json` hält die historische fünfteilige Soll-Matrix dokumentiert. NBT-affinitätsgebundene Reagenzien werden über den vorhandenen Ars-Magica-AffinityHelper verglichen; Wassertrank wird NBT-sensitiv unterschieden.

**v098b:** Registrierter `arsmagicalegacy:essence_refiner` mit realem Block, BaseContainerBlockEntity, NEUTRAL/DARK-Etherium-Consumer-Capability, **9 Slots** (historisch 5 Input + 1 Output + 3 Keystone), serverseitigem 400-Tick-Rezeptablauf und tatsächlich gebundenen Etherium-Generatoren. Historische Energieanforderung **12,5 pro Tick**, im Ganzzahl-Forge-Port als wechselnde 13/12 realisiert; eine komplette Rezeptoperation kostet **exakt 5.000** Etherium. Keine Rezeptausgabe ohne volle bezahlte Progression und Platz im Output. Pausierung bei Energieausfall; Fortschritt/Inventar/Quelle in Chunk- und Server-NBT. Schutz gegen clientseitige Energieerzeugung, blockierte Ausgabefächer und unsichere Creator-Slots.

**GUI:** Registriertes Menü und tatsächlich bedienbarer Client-Screen mit Rezeptkreuz, Output, Keystone-Slots, normalem Inventar und Fortschrittsanzeige. **Achtung: Die GUI ist zunächst eine funktionale modernisierte Oberfläche, kein fertiger Pixel-für-Pixel-Port des historischen `essenceExtractorGui.png`.** Das alte GUI-Artwork, Keystone-Berechtigungssemantik und weitere Originaldetails stehen für CP5-Politur noch offen.

**Historisches Blockrezept:** Original `PDP / OAO / PPP` (Planken, Diamant, Obsidian, Arcane Ash) anstatt frei erfundenem Platzhalter.

**v098c:** Originale Refiner-Blockgrafiken `side`, `top`, `front_idle`, `front_active` und originalgetreue `high_essence_core`, `pure_essence_core` sowie `deficit_crystal`-Sprites mit SHA256-Prüfung aus der Original-JAR. Beim Pure-Core-Item ersetzt der Patch die in CP3 v0.84 ausdrücklich vorläufige Base-Core-Kopie durch den echten Pure-Core-Sprite.

**v098d:** Sieben zusätzliche Forge-GameTests im Quellcode:
1. Alle 25 Original-Rezeptarrays und richtige Core-Output-Positionen.
2. Vollständiges Base-Essence-Core-Rezept mit tatsächlichem 5.000-Etherium-Obeliskenverbrauch.
3. Beide High- und Pure-Core-Zutatenfolgen gegen echte Affinity-Essences.
4. Keine Energie ⇒ keine gratis Erzeugung.
5. Inventar, Progress und gebundener Provider über NBT-Save/Reload erhalten.
6. Fremder/voller Output ⇒ keine Entnahme, kein Item-Verlust.
7. Originaler Wassertrank gilt; Gifttrank wird nicht als Wasser akzeptiert.

**v098e:** Sichtbarkeit von Essence Refiner, Base/High/Pure Essence Cores und Deficit Crystal in den bestehenden Forge-Creative-Tabs, statt neue inkompatible Creative-Registries.

**Statischer Abschluss-Gate:** `arsmagica-fixes/test_v098_cp5_refiner.py` kontrolliert alle Registrierungen, Inventar, echte Maschine, 25 Rezepte, 7 Sprite-SHA256 und 7 definierte Forge-Tests.

## Status der sechs Maschinen

| Historische Maschine | Aktueller CP5-Stand |
|---|---|
| Essence Refiner | **SOURCE-IMPLEMENTED v0.98** – 25 Rezepte, Block/BE, echtes Etherium, GUI, Sprites und GameTests; Laufzeit-Abnahme offen |
| Calefactor | **OFFEN** – historisches 220-Tick- und 0,85-Etherium/Timer-Smelting, 2 Slots, GUI, Block/BE |
| Armor Imbuer | **OFFEN** – echte Infusionsstufen, Zaubereffekte, Rüstungs-NBT, GUI |
| Arcane Reconstructor | **OFFEN** – Original-Reparaturregeln, Etherium/Itemkosten, GUI |
| Arcane Deconstructor | **OFFEN** – Rezept-Dekonstruktion, Reststoffrückgabe, GUI |
| Magician's Workbench | **OFFEN** – spezielles Inventar, historische Workbench-Crafting-Regeln, GUI |

### Release-Gate

**Nicht abgeschlossen:** Keiner der neuen v0.98-Forge-GameTests ist in einer echten Forge-JVM gelaufen. Kein erfolgreicher neuer Gradle-/Java-17-Build, keine freigegebene JAR, keine Survival- oder Zweispieler-Abnahme nachgewiesen. Die beiden GitHub-Workflows bleiben wegen des Actions-Limits **manuell ausführbar**; `build_without_actions.py` ist ebenfalls weiterhin verfügbar. Der User möchte die JAR **erst nach Fertigstellung aller Checkpoints**.

**CP5-Status: PARTIAL (1/6 Maschinen auf Quellcode-Ebene umgesetzt, 0/6 live abgenommen).** Als nächstes die echte Calefactor-Implementierung und danach Armor Imbuer, Reconstructor, Deconstructor, Workbench.
