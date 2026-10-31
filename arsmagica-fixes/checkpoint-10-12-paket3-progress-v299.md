# Päckchen 3 – CP10 + CP12 – Quellcodefortschritt v2.99

**31. Oktober 2026** · **Minecraft 1.20.1** · **Forge 47.4.10** · **Java 17** · `arsmagicalegacy`.

**Status: SOURCE-CANDIDATE, NOT RUNTIME-ACCEPTED.** Keine Forge-Kompilierung, keine GameTest-Ausführung, kein Survival- oder Multiplayer-Test und keine neue spielbare Mod-JAR im Rahmen dieses Päckchens. Die Original-JAR-Abnahme bleibt bei CP15.

## CP10 – originale Kreaturen / Mage-Fraktionen / Rift

**Bereits implementiert:** sechs neue Kreaturen (Hecate, Darkling, Earth/Fire/Water/Mana Elemental), drei Mage-Typen (Light, Dark, Mage Villager), Rift-Storage-Entity, Schutz für temporäre Rift-GUIs, Watery Grave, Mana Elemental mit Mana-Capability, Rift-Korruptionsritual, Spawn-Biome/Drops, originalorientierte Skin-Auswahl und Battle Chicken/Hell Cow über frühere Patches. Vorhandene Summons/Entities werden nicht dupliziert.

**Neue v2.95:** Die Mage-KI prüfte bisher `tickCount % 200 == 0 && bookTier()==0`. Sobald ein Mage Stufe 1 erreichte, konnte er beim späteren Anstieg des Spielers auf Magic Level 30 nie mehr Stufe 2 bekommen. Jetzt wird bis Stufe 2 weiter nach Spielern gesucht; `cp10PromoteTierFromPlayerLevel` lässt die Stufe serverseitig nur von 0→1→2 steigen. Die bestehende NBT-Speicherung `cp10MageBookTier` bleibt erhalten. Kein kostenloses eigenes Mana oder willkürlicher Bonus für Spieler.

**Neue v2.97:** Die 18 bestehenden CP10 Forge-GameTests (`EclipseCP10CreatureGameTests` 6, `EclipseCP10CompletionGameTests` 7, `EclipseCP10MageGameTests` 5) werden genau einmal von `src/test/java` in `src/main/java` **verschoben**, weil Forge `runGameTestServer` das normale Mod-Hauptquellset benötigt. Sie sind danach theoretisch discoverable, aber ausdrücklich noch nicht ausgeführt.

## CP12 – Air Sled / Sammelbesen / Slipstream / Utility

**Bereits implementiert:** fliegendes Air Sled und echter 30-%-Air-Guardian-Drop, soulbound Rückgabe; 10-Slot-Sammelbesen mit Chest-/Inventory-Bindung; Slipstream mit Etherium-Energie; Everstone, Crystal Marker, Spell Export, Astral Barrier und 46 bereits definierte CP12-GameTests.

**Neue v2.96:** `EclipseMagicBroom.readAdditionalSaveData` akzeptiert nur gültige BYTE-Slotindizes 0–9, überschreibt den ersten gültig wiederhergestellten Slot nicht mit duplizierten Einträgen und akzeptiert keine Stacks über der für Item und Container erlaubten Anzahl. Normale, zuvor korrekt gespeicherte Inventare behalten ihre Inhalte. Dies verringert Fehlverhalten bei kaputten/alten NBT-Daten, ersetzt aber keine vollständige Item-Duplikationsabnahme.

## Neue GameTests v2.98 / Source-Gate v2.99

Vier zusätzliche Forge-GameTests sind im **Main-Quellset** definiert (`EclipsePaket3EntityGameTests`):
1. Light Mage kann von Magic Tier 0 über 1 zu 2 aufsteigen und wird bei später geringeren Spielerlevels nicht zurückgesetzt.
2. Dark Mage speichert Tier 2 über `cp10MageBookTier`.
3. Magic Broom übernimmt bei doppeltem Saved-Slot nicht irrtümlich den zweiten Stack.
4. Magic Broom verwirft übergroße oder mit falschem Slot-Typ gespeicherte Items.

`v299_cp10_cp12_paket3_source_gate.py` überprüft die Quellcode-Anker, einmalige Registrierungen, die drei verschobenen CP10-Testklassen sowie alle vier neuen Tests und schreibt `cp10_cp12_v299_paket3_source_evidence.json`.

**Zählung:** 18 bestehende CP10 GameTests werden discoverable, 4 neue CP10/CP12-GameTests kommen hinzu. Daneben bestehen 46 frühere CP12-Tests. **Alle noch 0 hier tatsächlich ausgeführt.**

## Technische Integration und Restaufgaben

Full workflow: `v294` → `v295` (Mage Tier) → `v296` (Broom Save-NBT) → `v297` (CP10 test discovery) → `v298` (4 new tests) → `v299` (final source gate) → Forge build/CP15.

**Nicht abgeschlossen:** vollständige Original-NPC-Spellgrammar, individueller MageVillager-Beruf/Worldgen (CP13), visuelle Rift-Geometrie und sämtliche Original-Boss/Mob-Animationen, exakte Spawnraten, alle realen Air-Sled/Broom-Steuerungen und chest-/hopper-/modpackübergreifende Transaktionen, dedicated server 2-player Save/Reload. Die Patches sind nicht gegen eine echte Forge-JAR kompiliert.

**Nächste Phase gemäß Nutzer-Roadmap:** Päckchen 4 = CP13 (Weltgenerierung und letzter inhaltlicher Originalvergleich), anschließend CP15 mit vollständigem Forge-Build, GameTests, Client, Survival, Multiplayer und finalem Release.
