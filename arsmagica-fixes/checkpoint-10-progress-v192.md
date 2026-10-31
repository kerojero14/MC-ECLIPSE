# CP10 – Ergänzung v1.91–v1.92 (29. Oktober 2026)

Die ausführliche erste CP10-Fortsetzung v1.84–v1.90 ist dokumentiert in `checkpoint-10-progress-v190.md`.

**Aktueller Stand: v1.92, CP10 teilweise implementiert, keine erfolgreiche Forge-/Survival-Abnahme.**

## Zusätzliche Patches
- **v1.91 `v191_cp10_spawn_egg_item_models.py`**: Alle sechs neuen Kreaturen bekommen reale generierte `minecraft:item/template_spawn_egg`-Item-Modelle im **korrekten** Upstream-Pfad `src/main/generated/assets/arsmagicalegacy/models/item`. Dieser Pfad wurde an den bereits vorhandenen Upstream-Spawn-Eiern verifiziert; ohne diese Dateien würden die neuen Spawneier ihre Textur vermissen. Der Source-Gate `test_v191_cp10_source_gate.py` wurde entsprechend erweitert.
- **v1.92 `v192_cp10_water_elemental_aquatic_ai.py`**: Die durch v1.87 ermöglichten Wasser-Spawns machten eine ergänzende Korrektur notwendig. Water Elemental kann jetzt unter Wasser atmen und schwimmt mit eigenem `RandomSwimmingGoal`; die nicht-aquatischen Elementals behalten ihr `WaterAvoidingRandomStrollGoal`. Das verhindert Unterwasser-Ertrinken und Wasserflucht. Source-Gate `test_v192_cp10_source_gate.py` prüft das statisch.

## Übersicht
- **Sieben neue Originaltypen als Quellcode:** Hecate, Darkling, Earth, Fire, Water, Mana Elemental und temporäre Rift Storage Entity.
- **Sechs reale historische öffentliche PNG-Skins** aus `Mithion/ArsMagica2`, 1.10.2-Pixelidentität nicht verifiziert.
- **Sechs Spawn-Eier samt tatsächlichen generierten Modellen**, acht historische Regionen nachgebildende Biome-Modifier, sechs Monster-Loot-Tabellen, existierender persönlicher Rift-Speicher weiterverwendet.
- **Sechs Forge-GameTests definiert, null tatsächlich ausgeführt.** Der aktuellste Source-Gate liegt bei `test_v192_cp10_source_gate.py`.
- Beide GitHub-Workflows sind `workflow_dispatch`-only; alle CP10-Patches v1.84–v1.92 sind der Reihe nach eingetragen, keine GitHub Actions gestartet.
- **Wichtig:** Die gesamte v1.92-Patchkette wurde noch nicht gegen ein echtes Upstream-Checkout ausgeführt oder mit Java 17 / Forge 47.4.10 kompiliert.

## CP10-Fortsetzung noch offen
- Historisches *Watery Grave* statt temporärem Slowness, volle Mana-Elemental-Überlebensökonomie und genauere historische KI/Sounds/Animationen.
- Rift-Inert-Spawner-Ritual, Menü-Lifecycle/Entfernungs-/Close-Sicherheit, originaler persönlicher Speicher-/Spielertod-Abgleich.
- Weitere seltene Entity-Hilfsmechaniken, originale Mobmodelle statt vorläufiger humanoider Geometrie, genaue 1.10.2-Spawnraten/Originalloot.
- 6 CP10 GameTests, Client/Dedicated Server, Survival und Multiplayer wirklich durchführen.
- CP12 bleibt verantwortlich für die echten reitbaren `EntityAirSled` und `EntityBroom`-Fahrzeuge.

**CP10 bleibt PARTIAL; die erfolgreiche technische Abnahme steht noch aus.**
