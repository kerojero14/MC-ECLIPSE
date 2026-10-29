# CP9 – Abschluss der Guardian-Quellcodearbeiten v1.83

**Datum:** 29. Oktober 2026 · Minecraft 1.20.1 · Forge 47.4.10 · Java 17  
**Stand:** `1.5.0-restored.183` · `arsmagicalegacy`

> **Status: CP9 GUARDIAN-FEATURE-QUELLCODE MEILENSTEIN ABGESCHLOSSEN.**  
> **NICHT abgeschlossen:** tatsächliche Forge-Integration, historische 1.10.2-Paritätsabnahme, Multiplayer, Survival und Release-JAR. **Kein GitHub-Action-Lauf**. Die Testklassen sind definiert, nicht ausgeführt. Air-Sled-Originaldrop hängt an der echten Flug-Entity aus CP12.

## Originalvergleich
- Öffentliche historische Quellbasis `Mithion/ArsMagica2` (Guardian-Entities und `bosses/ai`), Original-JAR-Inventar aus dem früheren Nutzer-Audit `ArsMagica2-1.10.2-1.5.1-19.jar`.
- **10/10 historische Guardian-Bosse** waren bereits als registrierte Entities in der Forge-1.20.1-Basis vorhanden: Water, Fire, Earth, Air, Ice/Winter, Lightning, Nature, Life, Arcane und Ender.
- **30/30 historische KI-Dateien** wurden unter `CP9_ORIGINAL_BOSS_AI_MATRIX_v169.json` bestehendem/modernisiertem Code zugeordnet. Das ist ein *Mapping* und kein Beweis, dass alle Angriffe historisch 1:1 funktionieren. Historisch `EntityAIEndergrip` ist kommentiert/inaktiv; `ISpellCastCallback` ist ein Interface.
- Vorhandene 1.20.1-Basis hat Bossbars, GeckoLib-Actions, Angriffssounds, prefabricated Spells und etwa 24 eigene moderne Boss-AI-Klassen. Keine doppelte Entityregistrierung.

## CP9 v1.67–1.72: tatsächlich hinzugefügte Bossfunktionen
1. **Nature Guardian:** `EclipseNatureShieldBashGoal` mit 2 Schaden, 4 horizontal / 0.325 vertikal Rückstoss, gerichteter Trefferzone, eigener AI-Angriff.
2. **Lightning Guardian:** `EclipseLightningBoltStrikeGoal`, 7-Tick-Telegraph, 20-Block-Reichweite, 80% Chance auf 3 Schaden, serverseitige Blitzpartikel, ggf. Unterbrechung von Flug/Reiten.
3. **Fire Guardian:** `EclipseFireDiveGoal` für echten Dive/Nova mit 300-Tick-Cooldown, Flammen-AoE, Feuerstatus und Sound. Passiver Fire Shield auf historisch 2 Schaden reduziert, Feuer heilt den Boss wieder.
4. **Ender Guardian:** `EclipseEnderProtectGoal` für Selbstdispel nach echtem Treffer. Ender Rush repariert: 30-Tick-Action/18–30-Rush, **höchstens ein 15-Schaden-Hit** statt wiederholtem Schaden/Heilung, 200 Heilung nur bei Kill, 60-Tick-Cooldown, Collision-/Worldborder-/Chunk-Prüfung.
5. **Zehn Loot-Tabellen:** 0–3 Essenzen der passenden Affinität (statt fester Einzelexemplare) und farblich richtig gewählte rote/grüne/blaue Infinity Orbs bei Player-Kill. NBT über die vorhandene 1.20.1 `ISkillPointItem`-API.

## CP9 v1.73–1.83: Abschlussarbeiten
- **v1.73:** Gemeinsame Bossbar nutzt `startSeenByPlayer`/`stopSeenByPlayer` und stoppt das falsche Spieler-Scannen um `0,128,0`. Der Life Guardian ist nicht mehr permanent unverwundbar, sondern nur solange seine beschworenen Minions leben; historische Selbstheilung 2 HP / 40 Ticks ergänzt.
- **v1.74:** Arcane-Guardian-Runenschild mit serverseitigem Front-Counterstrike, 2.5 Rückstoss und 20% Dämpfung von Fronttreffern. **Noch keine genaue visuelle Rune-Rotation**, darum bis CP14 als *Annäherung* markiert.
- **v1.75:** Water-Guardian-Klone aktivieren nach Treffer wieder die fehlende `uberSpinReady`-Spezialattacke. Der Master führt einen eigenständigen AoE-Spin aus. Serverseitiges Spawn und NBT-Persistenz ergänzt.
- **v1.76:** vier echte historische Spezialitems als registrierte, nutzbare Itemklassen: Life Ward (+1 Absorption/80 Ticks im Hotbar, max.20), Lightning Charm (NBT `IsActive`, Sneak-Use und 16/5-Blöcke-Drop-Magnet), Nature Scythe (7 Meleewert und 250-Mana-Wurf mit rückkehrendem `NatureScythe`) sowie Winter Guardian Arm (6 Meleewert, Frostslow und 250-Mana-Wurf mit rückkehrendem `WintersGrasp`).
- **v1.77:** Fire Ears, Earth Armor, Water Orbs und Ender Boots sind tatsächlich tragbare `ArmorItem`-Typen in den vier korrekten Ausrüstungsslots, nicht inerte Namens-Items. Arcane Guardian Spellbook erweitert das echte `SpellBookItem` mit 40-Slot-Inventar, GUI und Casting. **Zusätzliche 1.10.2-Armor-Boni und individuelle Renderermodelle stehen als CP11/CP14-Abhängigkeiten offen.**
- **v1.78:** neun echte historische 30%-Spezialbeute-Pools in den jeweiligen Boss-Loot-Tabellen (mit originaler Player-Kill-Bedingung, wo historisch vorhanden). Die zehnte ist Air Sled vom Air Guardian: **nicht als Dummy eingetragen**, sondern bei CP12 mit echtem Fluggerät fertigzustellen.
- **v1.79:** echte historische öffentliche `Mithion/ArsMagica2`-PNG-Sprites für Life Ward, Lightning Charm, Nature Scythe und Ender Boots. Die anderen seltenen Items haben ausdrücklich **provisorische Vanilla-Icons** bis CP14. Öffentliche 1.7.x-Assets sind nicht zwingend bytegleich zur Nutzer-JAR 1.10.2.
- **v1.80:** Die vorhandenen NatureScythe- und WintersGrasp-Projektile rufen nun `super.tick()` auf, damit ihre Rückkehrdauer tatsächlich fortschreitet. Wird der Besitzer entladen, wechselt die Dimension oder stirbt er, droppt die seltene Waffe als ItemEntity statt verlorenzugehen.
- **v1.81:** sechs weitere echte Forge-GameTest-Methoden als Quellcode (Life Guardian ohne/mit Minions, Water-Klon-Angriff, Arcane-Schild, Life Ward und Lightning Charm).
- **v1.82:** Life Guardian speichert seine Minion-UUIDs, rekonstruiert Referenzen auf dem Dedicated Server, sichert die Schutzphase nach Reload, setzt nach 200 Ticks verwaiste Minion-Referenzen zurück und säubert Minions nach Boss-Tod.
- **v1.83:** zwei weitere Forge-GameTest-Methoden für gespeicherte Life-Minions und Water-Uber-Spin.
- Quelle: `test_v183_cp9_source_closure_gate.py` prüft statisch alle Bossquellcode-Hooks, die zehn allgemeinen Loot-Tabellen, die neun seltenen Drops, vier echte Original-PNGs und **12 CP9-GameTests**. **Nicht ausgeführt.**

## Integrations-/Qualitätsbelege
- Neue Quellcode-Patches laufen in beiden Workflows einmalig nach v1.72 bis v1.83. Die v1.66-CI-Reihenfolge wurde bereits von einer doppelten v1.39–v1.43-CP7-Anwendung befreit; beide Workflows bleiben **`workflow_dispatch` ONLY** und wurden nicht gestartet.
- **12 CP9-GameTests definiert, 0 ausgeführt.** Aus CP7/8 zusammen vorher 38 definiert; damit **50 relevante definierte Tests**, nicht 50 ausgeführte Tests. Früher ältere v0.67-Builds belegen nur diese Basis, nicht die v1.83-Patchkette.
- **Wichtiger Vorbehalt:** Ohne Anwendung und Java-17/Forge-Compile auf einer echten Upstream-Checkout-Version sind Unverträglichkeiten wie geänderte Methoden, Code-Generierungs-Pfade oder fehlende Ressourcendateien möglich. Der Source-Gate ist kein Compiler.

## Ehrliche Grenzen zum Original / Cross-Checkpoint-Arbeit
- **CP12-Blocker:** Air Guardians historische 30%-Spezialbeute ist **Air Sled** mit realem steuerbarem Fluggerät, erst nach CP12-Entityregistrierung und Flugmechanik in die Loot-Tabelle aufnehmen. Diese Lücke kann CP9 nicht mit einem fake Flugitem „schliessen“.
- **CP11-Blocker:** Original Guardian Armor (Earth Armor, Fire Ears, Water Orbs, Ender Boots), Sonderboni/Renderer/Fähigkeiten, Soulbound-Loot-Schutz und finale Werte gegen die konkrete Original-JAR abnehmen. Die bestehenden vier Ausrüstungsitems sind tragbar, aber noch nicht in jedem Armor-Event-Detail originalgetreu.
- **CP14-Blocker:** exakte Mage/Guardian-Kampfanimation, Rune Rotation beim Arcane Boss, Sprite- und Sound-Parität inkl. Art aus der 1.10.2-JAR.
- **CP15-Blocker:** komplette reale Patch-Anwendung, kompilierter Java17/Forge47.4.10 Client/Dedicated Server, 12 neue Boss-GameTests + vorhandene Boss-Ritualtests, Save/Reload, Bossbar-Tracking, 2-Spieler-Kampf, Tod/Loot und Modpack-Kompatibilität.
- **Kein finales Artefakt/JAR.** `CP9 SOURCE-CLOSED` meint nur, dass die geplanten **Boss-Kampfsystem-Patches** geschrieben und dokumentiert sind, nicht, dass sie build-, test- oder releasebestätigt sind. Nicht alle 30 KI-Hilfsklassen sind 1:1 eins-zu-eins portiert.

**Nächster Schwerpunkt: CP10**, während CP12/CP11/CP14 die bereits ausgewiesenen Original-Abhängigkeiten ergänzen. Ein echter Build muss vor der finalen Release-Zusage stattfinden.
