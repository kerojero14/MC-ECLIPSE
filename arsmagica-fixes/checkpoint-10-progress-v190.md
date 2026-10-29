# CP10 – Fortschritt v1.90 (29. Oktober 2026)

**Projekt:** MC Eclipse, Ars Magica 2 (Original-JAR 1.10.2-1.5.1-19), Portziel Minecraft 1.20.1, Forge 47.4.10, Java 17, `arsmagicalegacy`.

**STATUS: CP10 PARTIAL – Quellcodefortschritt v1.90, nicht kompiliert, nicht gespielt.**

## Bestandsabgleich (ohne Doppelregistrierungen)
- Schon vor CP10 vorhanden: Dryad, Light/Dark Mage auf Basis `Mage`, Mana Creeper, Mana Vortex; Battle Chicken und Hell Cow sind bereits durch v0.53 als vollwertige registrierte Sonderbeschwörungen mit KI/Modellen im Quellcode vorhanden.
- Original `Mithion/ArsMagica2/src/main/java/am2/entities` enthält zusätzlich `EntityHecate`, `EntityDarkling`, `EntityEarthElemental`, `EntityFireElemental`, `EntityManaElemental`, `EntityWaterElemental`, `EntityRiftStorage`, ausserdem historische Fahrzeugtypen `EntityAirSled` / `EntityBroom` (CP12) und mehrere Hilfs-Entities.
- Der moderne Upstream hatte bereits `RiftHelper`, `RiftContainer`, `RiftMenu`, `RiftScreen` und persönlichen 54-Slot-Rift-Speicher, aber `Rift.invoke(BlockHitResult)` gab nur `EFFECT_FAILED` zurück. Daher wurde **kein zweites Speicherformat implementiert**.

## Implementierte Patches v1.84–v1.90
1. **v1.84** – echte Hecate- und Darkling-EntityTypes `arsmagicalegacy:hecate`, `arsmagicalegacy:darkling`, Attributes, Spawn-Eier, SpawnPlacements, Renderers und lokalisierte Namen. Hecate basiert auf Zombie-KI, hat 12 HP/5 Nahkampfschaden/5 Rüstung, Unsichtbarkeit 60 Ticks/600-Tick-Cooldown nur auf HARD, Tageslichtschwäche und persistierten Cooldown. Darkling ist ein kleiner springender Nahkampfgegner mit 7 HP, echtem `LeapAtTargetGoal` und synchronisiertem NBT-Aggrostatus.
2. **v1.85** – 6 **echte öffentliche historische Original-ArsMagica2-PNGs** für Hecate, Darkling, Earth, Fire, Water und Mana Elementals. Aus öffentlichem `Mithion/ArsMagica2` (1.7.x), **noch nicht pixelweise gegen die vom Nutzer verwendete 1.10.2-JAR verifiziert**. Originale komplexe Mob-3D-Geometrie und Spezialanimationen bleiben CP14-Aufgabe, aktuelle Clients nutzen einfache humanoide Modelle, aber nicht unsichtbare Renderer.
3. **v1.86** – vier einzelne Entity-Registrierungen `earth_elemental`, `fire_elemental`, `water_elemental`, `mana_elemental`; tatsächliche gemeinsame AI-Basis und pro Element eigenständiges Verhalten:
   - Earth: historisch 12 HP/14 Rüstung, langsamer Nahkampf.
   - Fire: 15 HP/5 Rüstung, 20-Tick echte Fireball-Projectile-Attacke, Immune to Fire, Schaden bei Nässe. Das Serverprojektil entzündet absichtlich **keine Bauwerke**, anders als Vanilla-SmallFireball.
   - Water: Wasser-Nahkampf mit Rückstoss und 100-Tick-Verlangsamung. **Das historische WateryGrave ist hier erst als Slow-Annäherung integriert**, echter Status-/Rendererabgleich steht in CP11.
   - Mana: 35-Tick-Ladungsfenster, historisch 43% Miss, 1 Magieschaden und Manaabzug abhängig von Spieler-Magielevel; Heilung/Hard-Buffs bei grossem Drain.
4. **v1.87** – acht Datenpaket-`forge:add_spawns`-Biommodifikatoren nach originalem `EntityManager.initializeSpawns`: Hecate Overworld und 2× Nether, Darkling ausschliesslich Nether (Gruppen 4–8), Earth in Hügeln/Bergen, Fire in Nether, Water in Ocean und Rivers, Mana in Overworld. Für Fire ist die alte hohe Helligkeit zugelassen, Water spawn in `IN_WATER`. Gewichte sind **bewusste konservative Port-Balancingwerte**, keine nachgewiesene 1.10.2-Config-Parität. Forge 1.20.1 BiomeModifier-JSON-Format bestätigt.
5. **v1.88** – sechs eigene Loot-Tables (Hecate selten Ender-Essence, Mana Elemental Mana Cake + selten Arcane-Essence, Water selten Water-Essence; Earth/Fire/Darkling hatten keine expliziten historischen Drops). Moderne Affinitäts-NBTs genutzt. Die historische `dropRareDrop`-Wahrscheinlichkeit ist erst grob mit 2.5% approximiert; Looting/rare-Mechanik muss originalverifiziert werden.
6. **v1.89** – **echte Rift Storage World-Entity** `arsmagicalegacy:rift_storage` mit 1200-Tick-Lebensdauer, 1–3 Slots-Reihen, partikelbasiertem Portal-Effekt, Unverwundbarkeit, NBT-Age/StorageLevel und vorzeitigem Schliessen per Sneak+Rightclick. Normales Klicken öffnet *das bestehende persönliche RiftHolder-Inventar* des jeweiligen Spielers, höchstens mit Berechtigung `AMPermissions.MAX_RIFT_SIZE` und 1–3 Reihen. `Rift.invoke(...,BlockHitResult)` erzeugt jetzt serverseitig bei einem Treffer ein Rift, ohne in Chunks zu spawnen oder Blöcke zu überschreiben. Die historische `Rift`-Ritual-Nebenmechanik **Spawner → Inert Spawner** ist noch nicht implementiert.
7. **v1.90** – sechs CP10-Forge-GameTest-Methoden *definiert* (Hecate Attribute, Darkling-Aggro, Earth-Rüstung, Fire-Immunität, Water-Angriff/Slow und Rift-Level/TTL NBT). **0 ausgeführt**. Eigener statischer Source-Gate `test_v190_cp10_source_gate.py` prüft sieben Registrierungen, sechs originale PNGs, acht Biommodifikatoren, Loot, Renderer, Spell-Hook, Save-NBT und frühere Battle Chicken/Hell Cow – ebenfalls **noch nicht ausgeführt**.

## Kritischer Abnahmestand
- Repo: `kerojero14/MC-ECLIPSE`, Branch `audit/arsmagica-v080-cp3-survival-acceptance`.
- Beide weiterhin **`workflow_dispatch` ONLY**-Workflows führen bei manueller Auslösung die CP10-Patchreihe nach v1.83 einmalig aus. **Hier keinerlei Actions gestartet**.
- Aktuelle Patchserie v1.90 wurde **nicht in einer lokalen Upstream-Checkout-Reihenfolge angewendet**, Java17/Forge 47.4.10 **nicht** kompiliert, kein Client/Dedicated Server gestartet.
- Vorherige Zahl CP7+CP8+CP9: 50 relevante GameTests definiert, hier CP10 plus 6 = **56 definierte CP7–CP10, 0 bestätigte ausgeführte auf v1.90** (exklusive älterer CP0–CP6-Tests).
- Code- und Ressourcen-Stilansprüche sind noch nicht produktionsgeprüft. Die historische Atlas-Textur kann bei aktuellem vereinfachtem Humanoid-Modell zunächst UV-Unterschiede zeigen.

## Was CP10 noch fehlt
- Historische Hecate-Arm-Animationen, Darkling-Modell, individuelle Elemental-Geometrien, Partikel/Sounds, genaue KI- und Spawnspezifikationen (CP14-Originaltreue).
- Water `WateryGrave` als tatsächlicher historischer Status, Mana Elemental vollständige Mana-Eigenressource/Despawnregel, Fire-Elemental item-cooking visuals, Hecate Mob-Skin-Alignment und Schwierigkeit/Daylight 1:1.
- `Rift`-Spell: Inert-Spawner-Korruptionsritual und vollständige ursprüngliche GUI-/Laufzeitparität; nach Rift-Schliessung müssen geöffnete Rift-Menüs auch sauber invalidiert werden.
- Weitere historische Spezial- und Hilfsentities und Beschwörungen mit Faction-/Owner-/PvP-Parität; bestehende Battle Chicken/Hell Cow nicht erneut registrieren. Insbesondere Summon-, Combat-/Aurum- und Server-Neustart-Tests.
- Echtes Spawn-Limit-/Looting-/No-Grief-/Dimension-/40-Modpack-Survival und Multiplayer-Test.
- **Vor CP10-DONE:** gesamte Patchkette wirklich bauen, alle GameTests laufen lassen und Gameplay-/Originalparität testen. Aktuell CP10 PARTIAL.

**Nächster Quellcode-Schritt:** Mana-Elemental-Eigenressource/Watery Grave und Rift-Container-Lebensdauer sowie die restlichen historischen Summon-AI-Fälle.
