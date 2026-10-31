# CP10 – Guardian-Nachfolge: Kreaturen, Magier, Beschwörungen und Rift
## Quellcode-Meilenstein v2.01 · 29. Oktober 2026

**Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · modid `arsmagicalegacy`**  
**GitHub:** `kerojero14/MC-ECLIPSE` · `audit/arsmagica-v080-cp3-survival-acceptance`.

> **CP10 SOURCE-MILESTONE (18 neue Patches von v1.84 bis v2.01) – NICHT als erfolgreich gebaute/gespielte Mod abgenommen.** Kein GitHub Actions-Lauf. Die 18 neuen CP10-Forge-GameTests sind **nur definiert** und **kein einziger auf v2.01 bestätigt ausgeführt**.

### Ursprüngliche Quellen
- `Mithion/ArsMagica2` Original-Entity-Klassen: Hecate, Darkling, Earth/Fire/Mana/Water Elemental, Light/Dark Mage, MageVillager, RiftStorage, original EntityManager.initializeSpawns().
- `Mithion/ArsMagica2/src/main/java/am2/RitualShapeHelper.java` mit `initCorruption()`: 2 mögliche Ausrichtungen, je 16 Wizard's Chalk + 4 Kerzen, ein Vanilla-Mob-Spawner im Zentrum.
- `Mithion/ArsMagica2/src/main/java/am2/spell/components/Rift.java`: original zwei Reagenzien `mobFocus` + Ender Essence, ein Inert-Spawner-Block als Ergebnis.
- `Mithion/ArsMagica2/src/main/java/am2/buffs/BuffEffectWateryGrave.java`: `applyEffect` und `stopEffect` sind tatsächlich leer; das Ziel erhält 100 Ticks Status, kein erfundener Slowness-Effekt.
- Historische public PNGs aus 1.7.x, **nicht** bitweise mit der vom Nutzer bereitgestellten 1.10.2-JAR abgeglichen. Deshalb Sprite-/Modellparität offen.

### Kein doppelter Basismod-Code
Bereits vorhanden und beibehalten: Dryad, Mana Creeper/Vortex, die zehn Guardians und die durch `v053_special_summons.py` hinzugefügten echten Battle Chicken und Hell Cow. Alte `Mage.java` bleibt als Basis/Registrierung bestehen, neue Light/Dark Mage sind eigene registrierte und funktionale NPC-Typen. Bereits vorhandene `RiftHelper`, persönliche `RiftHolder`-Capability, `RiftContainer`, `RiftMenu` und `RiftScreen` werden **wiederverwendet**, nicht dupliziert.

### Patches v1.84–v1.92
| Patch | Ergebnis |
|---|---|
| v1.84 | Hecate: 12 HP, 5 Angriff, HARD-Unsichtbarkeit und Tageslichtreaktion; Darkling: kleiner 7-HP-Gegner mit Sprungangriff und synchronisiertem Aggrostatus. Spawn-Eier, Attribute, Renderer. |
| v1.85 | 6 originale öffentliche AM2-Mob-PNGs: Hecate, Darkling, Earth/Fire/Mana/Water. |
| v1.86 | Vier getrennte Elemental-Entities: Earth (14 Armor), Fire (feuersicher und echte Fireball-Entity ohne Gebäudebrand), Water (Knockback), Mana (43%-Miss, echter Mana-Abzug, 35-Tick-Fenster). |
| v1.87 | 8 Forge-Biome-Modifier, ursprüngliche regionalen Spawns nachgebildet: Darklings im Nether, Fire im Nether, Earth in Bergen, Water in Gewässern, Hecate im Nether + Overworld, Mana in Overworld. Gewichtung konservativ, nicht 1.10.2-config-identisch. |
| v1.88 | 6 historische Kreaturen-Loot-Tabellen, darunter Mana Cake und Affinity Essences. Seltenloot-Wahrscheinlichkeit zunächst approximiert. |
| v1.89 | Rift-Blockzauber erzeugt eine reale 1.200-Tick-World-Entity, 1–3 Zeilen, persönliche Rift-Capability, NBT, vorzeitiges Schliessen. |
| v1.90 | 6 Forge-GameTests definiert, nicht ausgeführt. |
| v1.91 | 6 tatsächliche Spawn-Ei-Itemmodelle im vom Upstream genutzten `src/main/generated/assets`-Pfad. |
| v1.92 | Water Elemental kann unter Wasser atmen und verwendet eigenen Swim-Goal. |

### Weitere Originalarbeiten v1.93–v2.01
| Patch | Ergebnis |
|---|---|
| **v1.93** | Water-Angriff wendet die bereits registrierte `AMMobEffects.WATERY_GRAVE` für 100 Ticks an, statt künstliche Vanilla-Slowness. Bestehenden GameTest aktualisiert. |
| **v1.94** | Mana Elemental initialisiert seine vorhandene echte 1.20.1-ManaHelper-Capability mit 300 Mana, speichert den tatsächlich verbliebenen Vorrat, rekonstruiert ihn nach Reload und stirbt bei tatsächlicher Erschöpfung. Keine freie Aufladung bei jedem Reload. Der historische Magielevel 15 wurde NICHT zusätzlich als eigenständiger Spell-Caster-Level nachgebildet; Ressourcenwirkung und Mana-Drain sind vorhanden. |
| **v1.95** | Sichere Rift-Menüs: Klick über eine World-Rift-Entity öffnet `EclipsePortalBoundRiftContainer`. Wird der Portalanker entfernt, läuft ab, ist in anderer Dimension oder mehr als 8 Blöcke entfernt, gilt das Menü serverseitig als ungültig. Das normale Entität-Rift-Zauberziel bleibt erhalten. |
| **v1.96** | Das Original-`corruption`-Ritual wurde mit Nord/Süd- und West/Ost-Orientierung abgebildet, je 16 Chalk + 4 Kerzen (Vanilla-Kerzen als Ersatz der im Upstream nicht registrierten AM-Kerze). Genau ein Monster Focus + ein Ender Essence-Item im Radius 3. Erst bei vollständig gültiger Struktur werden Spawner und Reagenzien verbraucht; Ergebnis ist ein **wirklich platzierbarer** `arsmagicalegacy:inert_spawner` Block mit BlockItem, State, Model und Übersetzungen. Ein normaler Rift-Blockcast kann keine Spawner kostenlos zerstören. |
| **v1.97** | 7 weitere Forge-GameTests definiert: Watery Grave, initiale Mana-Capability, persistenter Mana-Restbestand, Tod bei Mana=0, invalides Rift-Menü, Schutz eines Spawners ohne Ritual, echter Inert-Spawner-Block. Nicht ausgeführt. |
| **v1.98** | Zwei eigenständige Light/Dark-Mage-Fraktionen als **echte NPCs mit Server-Fernkampfschaden und gegnerischen AI-Zielen**, Skin/Tier-NBT sowie Mage Villager mit echtem Vanilla-Tradingmenü, Ars-Magica-Rohstoff- und Spell-Parchment-Handelsangeboten und defensiver Magie. Der historische Spezialberuf ist **noch nicht als neuer POI/VillagerProfession** registriert (CP13). |
| **v1.99** | Erste sieben Originalskins und Renderer, 3 Mage-Spawn-Eier, progressionabhängige Light-/Dark-Mage-Spawns (nur ab durchschnittlichem nahen Magielevel 8), historische Rune-/Spell-Parchment-/Spellbook-Drops mit Originalchancen. |
| **v2.00** | **Vollständige öffentliche historische Texturserie** für 12 Light Mages, 10 Dark Mages und Mage Villager; synchronisierte Skin-Variante wird als echter Renderpfad verwendet. Bestehende 6 Kreaturenskins → **29 öffentliche Original-PNGs insgesamt**. Die Mesh-/Arm-Animationen sind 1.20.1-Vanilla-Übergangsmodelle, nicht die historischen AM2-3D-Modelle. |
| **v2.01** | 5 zusätzliche Forge-GameTests für Magier-Fraktionen, echten Fernkampfschaden, NPC-Trades, Skin- und Tier-NBT. **CP10 insgesamt 18 GameTests definiert, 0 auf v2.01 ausgeführt.** |

### Quellcode-Tatsachen
- **10 neue Entity-Registrierungen** aus CP10: Hecate, Darkling, 4 Elementals, Rift Storage, Light Mage, Dark Mage, Mage Villager.
- **29 originale öffentliche PNGs**, 9 Spawn-Eier mit ihren Itemmodellen; 10 vorsichtige Biome-Modifier; 8 Kreaturen-Loot-Tabellen, NPC-Händlerangeboten und realem Inert Spawner.
- **18 neue CP10 Forge-GameTests nur definiert**: 6+7+5. CP7–CP9 waren zuvor 50 definiert, insgesamt 68 relevante definierte CP7–CP10 GameTests, **keine erfolgreichen v2.01-Läufe behauptet**.
- `test_v201_cp10_source_milestone_gate.py` ist der statische Code-/Asset-Prüfer, **nicht ausgeführt**.
- Beide GitHub-Workflows enthalten die CP10-Patches der Reihe nach, laufen weiterhin ausschliesslich über `workflow_dispatch`. **Keine GitHub Actions gestartet** und kein von diesem Durchgang bestätigter Forge-Build.

### Für reale Freigabe weiterhin zwingend
1. **CP15 echte Integration:** ALLE Patches ab Upstream-Checkout bis v2.01 anwenden. Python-Fehler, Java-17/Forge-47.4.10-API-Fehler und Resource-Reload zuerst beheben. Dann Client **und** Dedicated Server starten.
2. Alle 18 neuen CP10-GameTests sowie CP7–9-Tests und Negativpfade ausführen. Insbesondere alle beiden Ritualausrichtungen mit fehlenden/wirklich passenden Reagenzien testen, unabhängige Spieler-Rift-Inventare, Menü-Schliessung bei Expiry/Teleport/Logout und Save/Reload bei Mana=0.
3. **CP14 visuelle Originalparität:** Hecate-Arm- und Darkling-Sprunganimation, vier echte Elemental-/Wizard-/Mage-Villager-3D-Modelle, originale Magiegeschoss-Animationen, charakteristische Sounds sowie sichtbare Rift-Geometrie (der jetzige Rift rendert per Client-Partikeln und ist noch kein originaler Portal-Mesh).
4. **CP13 Konfiguration & Worldgen:** die historischen konfigurierbaren Spawngewichte und Monster-Spawnfilter, eigener Mage-Villager-Beruf/Trade-Pool und Village-Integration. Vorsichtige 1.20.1-Gewichte sind keine exakte historischen Werte.
5. **Spiel-/Netzwerksicherheit:** 2 Spieler gegeneinander/zusammen im 40+ Modpack, Faction/Owner/Summon-/PvP-Interaktion, keine Feuer-/Blockgrief-Bugs, Mob-Loottables und Rituale bei Chunk-Unload und Serverneustarts.
6. **Historische Reagenzien-/Kollisionsabweichung:** Vanilla-Kerzen und ein echtes registriertes Inert-Spawner-Blockitem ersetzen die nicht mehr vorhandenen Originalregisternamen. Historische 1.10.2 Original-JAR nicht erneut dekompiliert oder binär abgeglichen.

**CP10 = Quellcode-Meilenstein abgeschlossen, technische Abnahme ausdrücklich OFFEN.** Das ist kein Beweis für eine spielbare oder fertige JAR.
