# CP11 – Affinitäten, Armor Imbuements und Guardian-Ausrüstung
## Fortschritts-/Quellcode-Meilenstein v2.08 · 29. Oktober 2026

**Ziel:** Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · `arsmagicalegacy`.  
**Branch:** `audit/arsmagica-v080-cp3-survival-acceptance` in `kerojero14/MC-ECLIPSE`.

> **Status: CP11 PARTIAL (QUELLCODE v2.08).** Sieben neue Patches v2.02–2.08 sind auf GitHub gespeichert. Sie sind **noch nicht gegen ein Upstream-Checkout angewendet**, **nicht in Java/Forge kompiliert** und **nicht im Spiel getestet**. 11 Forge-GameTests sind geschrieben, **0 ausgeführt**. Kein GitHub Actions-Workflow wurde gestartet.

### Originalvergleich statt Duplikatimplementierung

**32 Affinitätsfähigkeiten:** Der 1.20.1-Upstream `AMAbilities.java` enthält bereits exakt **32** ResourceLocation-IDs. Keine neuen Doppelfähigkeiten sind erforderlich. Sämtliche IDs haben bereits Handler-Aufrufe in `AbilityHandler` oder `TickHandler`. Problematisch waren jedoch Modifier-Lifecycle und Schadenszuordnung:
- `AffinityChangingEvent.Post` entfernte bisher alle Bewegungs-/Schwimm-/Angriffstempo-Modifier und stellte nur die gerade aktualisierte Affinität wieder her; andere aktive Boni konnten verschwinden.
- `STEP_ASSIST` wurde nicht überall ordnungsgemäss neu aufgebaut; Attribute wurden permanent statt transient gesetzt, sodass Logout/Respawn alte Werte konservieren konnte.
- Die `HEALTH_REDUCTION`-Logik entfernte und erzeugte jeden Tick den Modifier neu – unnötige Attribut-/Netzwerksynchronisierung.
- `MAGIC_DAMAGE` lag unter dem Verteidiger- statt dem Angreiferzweig. Dadurch konnte der Bonus auf **eingehenden** Magieschaden statt auf den ausgehenden Treffer wirken.
- `THORNS` reflektierte mit der ursprünglichen Schadensquelle statt einer eigenen Thorns-Quelle. Beim PvP zweier Spieler mit reflektierenden Fähigkeiten drohte erneute Reflexion.

**Armor Imbuements:** Die CP5-Armor-Imbuer-Maschine, 4 realen Slots, 14 Original-Tier-IV-NBT-IDs und XP-Kosten waren bereits vorhanden. CP11 baut nicht eine zweite Infusionsmaschine. Das historische `Mithion/ArsMagica2/armor/infusions`-Verzeichnis enthält die tatsächlichen `applyEffect()`- und Cooldown-Regeln; diese dienen als Quelle.

**Guardian Equipment:** Die vier bereits in CP9 registrierten Guardian ArmorItems behalten ihre Slots (Fire Ears Kopf, Earth Armor Brust, Water Orbs Beine, Ender Boots Füsse). Das alte `ItemsCommonProxy` nutzte bei **allen vier** `ArmorMaterial.GOLD`; die CP9-Earth-NETHERITE-Abweichung wird in v2.08 korrigiert. Original Earth Guardian Armor zeigte mit `getArmorDisplay()` 16 Icons, was nicht automatisch 16 echte Forge-Rüstungspunkte bedeutet; der spezielle Original-HUD-Pfad bleibt offen.

### Neue CP11-Patches

| Patch | Echte Quellcodeänderung |
|---|---|
| **v2.02** `v202_cp11_32_affinity_lifecycle_fixes.py` | Alle sechs Attributmodifikatoren bei jeder Affinitätsänderung neu berechnen; Login, Respawn und Dimensionswechsel; transient statt persistent; Health-Reduction-Churn beseitigen; offensiven Magic-Damage-Bonus korrigieren; Thorns rekursionssicher. Keine neuen registrierten Fähigkeiten. |
| **v2.03** `v203_cp11_original_14_armor_imbuement_effects.py` | Die 14 originalen `wtrbrth`, `freedom`, `fireprot`, `fallprot`, `recoil`, `highjump`, `lightstep`, `lifesave`, `healing`, `hungerup`, `wtrwalk`, `minespd`, `swimspd`, `dispel` erhalten echte Tick-/Jump-/Hurt-/Death-/BreakSpeed-Logik statt nur historischer NBT-IDs. Auf ausgerüstete Items und richtige Slots begrenzt. Cooldowns und Rüstungsschaden bei Procs werden tatsächlich abgebucht und im Item-NBT persistiert. |
| **v2.04** `v204_cp11_survival_armor_xp_and_tier_levels.py` | Echter serverseitiger Armor-XP-Aufbau aus erlittenem Kampfschaden und getöteten Mobs, gleichmässig auf vorhandene getragene Rüstung verteilt. Nutzt exakt die von der CP5-Maschine erwarteten NBT-Keys `AMArmorProperties.infusedXP` und `XPLevel`. Die historische XP-Level-Formel wurde gegen Integer-Überlauf korrigiert; TIER IV kostet weiterhin Rüstungslevel **66**. |
| **v2.05** `v205_cp11_affinity_armor_regression_gametests.py` | 8 neue Forge-GameTests definiert: 32 Ability-IDs, 14 Infusion-IDs, XP-Level 66, XP-Abbuchung, Slot-/Duplikat-Schutz, tatsächlicher Armor-XP-Aufbau, Life Saving samt 8000-Tick-Cooldown und 4 Guardian Slots. |
| **v2.06** `v206_cp11_guardian_soulbound_loot_and_death.py` | Die neun echten seltenen Guardian-Relikte aus CP9 erhalten wieder den ursprünglichen Soulbound-Gedanken: reale `cp11Soulbound`-Loot-NBT-Markierung. `LivingDropsEvent` sichert **nur** echte markierte Guardian-Items aus dem Spielertod, `PlayerEvent.Clone` überträgt die Liste und `PlayerRespawnEvent` fügt sie einmalig wieder ein; Inventarüberfüllung führt zu Itemdrops. Das ersetzt weder normale KeepInventory-Regeln noch verwandelt es fremde Items mit gefälschtem NBT in Soulbound. Historische Soulbound-Verzauberungs-ID/Glint ist hier noch nicht pixel-/Enchant-paritätisch. |
| **v2.07** `v207_cp11_guardian_soulbound_gametests.py` | 3 zusätzliche Forge-GameTests definiert: Whitelist der neun echten Guardian-Relikte, Nicht-Guardian-Fälschung zurückweisen, Armor-XP gleichmässig auf alle vier Slots verteilen. |
| **v2.08** `v208_cp11_guardian_armor_original_material.py` | Alle vier Guardian-Armor-Items benutzen nun das historische Gold-Basismaterial; Soulbound-NBT hat sichtbaren EN/DE-Tooltip. Earth-HUD-Anzeige 16 bleibt bewusst eine eigene CP14-Aufgabe. |

### Was an CP11 noch NICHT originalgetreu ist

- **Lightstep:** Im ursprünglichen Code wurde eine spezielle temporäre Mage Torch erzeugt. Die aktuelle Port-Variante gibt bei Dunkelheit kurz Nachtsicht und ein Item-Wear-Signal, um in diesem chaotischen 40+-Modpack keine unerlaubten, endlos vorhandenen Lichtblöcke zu platzieren. Genaues Lightstep inklusive automatischem Block-Lifecycle noch offen.
- **Fire Protection:** Original wandelt Lava in unmittelbarer Umgebung zu Obsidian/Cobblestone um. Die aktuelle Portvariante schützt/stoppt Lava-Schaden, ohne unaufgefordert andere Spielerbasen oder Weltblöcke zu verändern. Die echte Originalvariante kann künftig hinter Konfiguration/Claims-Schutz gesetzt werden.
- **Water Walking / High Jump / Recoil:** reale Wirkung ist vorhanden, der gesamte originale Input- und Movement-Physikabgleich mit Forge-, PvP- und anderen Mobility-Mods fehlt noch.
- **Guardian Earth Armor:** Historische 16-Icon-Anzeige und weitere Individualmodelle/HUDs fehlen in CP14; die vier Varianten haben echte Ausrüstungsslots und jetzt originale Materialbasis, nicht 1:1-Modelle.
- **Soulbound:** Der Schutz ist item-NBT-basiert, nicht als original numerisch identische Soulbound-Verzauberung rekonstruiert. Bei KeepInventory-, Graves-/Corpse- und Backpacks-Mods ist Multiplayer-Abnahme nötig.
- **32 Abilities:** Bestehende Dispatch-Wege plus Modifier-Lifecycle-Patch sind **kein Ersatz für 32 tatsächlich bestandene Einzeltests**. Alle Fähigkeiten müssen bei Schwellenwerten, Dimensionswechseln, Konflikt-Effekten, Todesfällen und zwei Spielern geprüft werden.
- **XP-Faktor:** Historisches `doXPInfusion()` verwendet einen Server-Konfigurationsfaktor. Der hier angelegte Schadens-XP-Faktor ist bewusst konservativ, muss in CP13 mit Originalwerten/Server-Konfig abgestimmt werden.

### Technischer Abnahmestatus und nächste Schritte
- `test_v208_cp11_source_gate.py` prüft 32 IDs/Dispatch, sechs Attributmodifier, 14 Imbuement-ID-Hooks, Armor-XP/66-Level, die 9 Soulbound-Loot-Tabellen, vier Gold-Armor-Varianten und **11 definierte CP11-GameTests**. **Dieses Gate wurde hier noch nicht ausgeführt.**
- Beide manuellen GitHub-Workflows `arsmagica-legacy-integration.yml` und `arsmagica-startup-diagnostics.yml` hängen die sieben CP11-Patches nach CP10 v2.01 in korrekter Reihenfolge an. Weiterhin nur `workflow_dispatch`, **keine ausgelösten Aktionen**.
- **11 CP11-Testmethoden definiert, 0 hier ausgeführt.** Zuvor CP7–CP10: 68, damit insgesamt **79 definierte CP7–CP11-Testmethoden**, ohne CP0–CP6. Das ist keine Erfolgsquote.
- Für CP11-Abnahme erforderlich: **Java17/Forge47.4.10-Compile, dedizierter Server, echte 32×Affinitäts-Matrix, alle 14 Imbuements gegen Original, 11 GameTests, Two-Player-LifeSaving-/Soulbound-/XP-/Graves-Modtests und Serverneustart**. Diese Schritte sind aktuell nicht erbracht.

**Status: CP11 PARTIAL – Quellcodefortschritt v2.08, keine fertige JAR, keine bestätigte Forge-/Survival-Abnahme.**
