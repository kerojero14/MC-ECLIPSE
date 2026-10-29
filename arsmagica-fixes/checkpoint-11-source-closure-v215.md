# CP11 – SOURCE-CLOSED v2.15 (29. Oktober 2026)
## Original Ars Magica 2 → Minecraft 1.20.1, Forge 47.4.10, Java 17

**Branch:** `audit/arsmagica-v080-cp3-survival-acceptance`; Repo `kerojero14/MC-ECLIPSE`.  
**Originalquelle:** historische `Mithion/ArsMagica2`-Quellen, `AffinityModifiers.java`, `armor/ArmorHelper.java`, `armor/ArmorEventHandler.java`, `armor/ArsMagicaArmorMaterial.java`, sämtliche 14 `armor/infusions`-Klassen, `ItemsCommonProxy.java`. Direkter erneuter Binärvergleich mit der Benutzer-JAR `ArsMagica2-1.10.2-1.5.1-19.jar` erfolgte in diesem Chat **nicht**.

> **Status CP11: SOURCE-CLOSED v2.15.** Die Quellcodeimplementierung und das zusätzliche Original-Quellcode-Audit sind in Patches vorbereitet. **Die vollständige Patchkette ist noch nicht auf einem Upstream-Checkout angewendet, Python-/Java-/Forge-Build und alle GameTests sind NICHT ausgeführt.** Dieser Status ist kein Beweis für Spielbarkeit, 1:1-Fidelity, unbeschädigte Saves oder Multiplayer-Stabilität. Keine JAR erstellt; keine GitHub Actions gestartet.

### Vorbestand und Entscheid gegen Duplikate
- **32/32** historische Affinitäts-Abilities `AMAbilities` existierten schon in der 1.20.1-Upstream-Basis und wurden in `AbilityHandler` und `TickHandler` angesprochen. CP11 erstellt **keine** zweite Ability-Registry.
- **14/14** originale Tier-IV-Rüstungsinfusions-IDs, 4-Slot-Maschine `EclipseArmorImbuer`, Menü und Server-Button waren bereits in **CP5 v1.01** angelegt. CP11 vervollständigt deren Effekt-, Ressourcen- und Sicherheitsmechanismen; **keine zweite Maschine**.
- **Vier Guardian-Armor-Items**, neun seltene Guardian-Drops existierten als Quellcode seit **CP9 v1.77/v1.78**. CP11 korrigiert Material & Soulbinding, keine doppelte Registrierung.
- **Archmage-Rüstung ist in historischem `ItemsCommonProxy` auskommentiert** (Felddeklaration, Instanziierung, Registrierung und Rezepte). Entsprechend **kein erfundenes aktiv spielbares Archmage-Set** in CP11.

### Patches v2.02–v2.08 (erster CP11-Schritt)
1. **v2.02:** Rebuild aller sechs relevanten aktiven Attributmodifikatoren nach *jeder* Affinitätsänderung, Logout/Respawn-/Dimensions-Lifecycle; ausgehender statt eingehender Magieschaden; rekursionsfeste PvP-/Enderman-Thorns und Health-Reduction-Modifier ohne serverseitigen Attributchurn.
2. **v2.03:** Alle 14 Tier-IV-Infusion-IDs bekommen tatsächliche Serverereignislogik. Reaktive Wasseratmung, Freiheit, Feuerschutz, Fallschutz, Rückstoss, Hochsprung, Lightstep, Lebensrettung, Notfallheilung, Hunger, Wasserlaufen, schnelleres Abbauen, Schwimmen, negativen Effekt entfernen. Cooldowns/Durability auf tatsächlich getragener Rüstung als Item-NBT.
3. **v2.04:** Bei tatsächlichem Kampf XP auf getragene Rüstung verteilt, `AMArmorProperties.infusedXP`, `XPLevel`; Level-66-Cost und overflow-sichere historische XP-Level-Kurve.
4. **v2.05:** 8 Forge-GameTests *definiert*.
5. **v2.06:** 9 echte seltene Guardian-Loot-Einträge erhalten Soulbound-NBT, echte LivingDrops/Clone/Respawn-Erhaltung, nur diese neun registrierten Relikte werden akzeptiert.
6. **v2.07:** 3 Forge-GameTests *definiert*.
7. **v2.08:** Erde-/Feuer-/Wasser-/Ender-Guardian-Rüstung verwendet wieder das originale GOLD-Basismaterial (alte Earth-NETHERITE-Abweichung entfernt); Soulbound-Tooltips EN/DE. Spezielles Earth-Armor-16-Icon-HUD ist eine separate Original-GUI/CP14-Aufgabe.

### Abschlussarbeiten v2.09–v2.15 (dieser Schritt)

| Patch | Implementierte Korrektur / Originalmechanik |
|---|---|
| `v209_cp11_affinity_death_lock_reconcile.py` | Kopiert `AffinityHolder.locked` beim NBT-/Death-Capability-Sync mit, synchronisiert echten Lock-/Unlock-State zum Spieler. Gesundheitsreduktion berücksichtigt nur die **tatsächlich aktive** Sonne-/Wasser-Bedingung statt der zufällig grösseren nichtaktiven Affinität. Aktualisiert alle Attribute idempotent alle 40 Ticks zur Absicherung von Fähigkeits-/Caps-Neuladungen. |
| `v210_cp11_original_optin_lightstep_lava.py` | Eigener registrierter vergänglicher `cp11_mage_torch`-Block mit **200-Tick-Scheduled-Removal**, Blockstate/Modell, keine Drops. Historische **3×5×3**-Lavaumwandlung von Fire Protection implementiert, nur Vanilla-Lava. Zwei echte Forge-SERVER-Configschalter, beide **false** als Standard, um unabsichtliche Landschaftsänderungen im Modpack zu vermeiden. Normaler ungefährlicher NightVision/Lava-Schutz bleibt Fallback. Original-Asset-/Claims-Ereignisparität ist nicht bewiesen. |
| `v211_cp11_ability_imbuement_matrix_gametests.py` | **47 GameTest-Methoden**: für jede der 32 Fähigkeiten ein eigener **Live-Datapack-Registry-Test** (nicht nur ein ID-Zähler), für alle 14 originalen Tier-IV-Effekte je ein eigener tatsächlicher ItemStack/NBT/SaveLoad-/Duplikatschutz-Test und ein 200-Tick-Lifecycle-Test für den MageTorch. **Noch nicht ausgeführt.** Live-Registry-Prüfung bedeutet ausdrücklich noch nicht den Nachweis aller 32 Effektwirkungen. |
| `v212_cp11_affinity_capability_safety.py` | Entfernt fragile private Reflektion auf `CapabilityProvider.valid` in `TickHandler`, benutzt Forge-LazyOptional der tatsächlich vorhandenen Affinity-Capability. `Affinity.NONE` wird als ResourceLocation über `.equals` verglichen; keine unnötigen doppelten Lock-Sync-Pakete. |
| `v213_cp11_fidelity_safety_gametests.py` | **6 weitere GameTests:** Lock+Tiefe-Copy bei Tod, 0–1-Affinitäts-Clamp, negativer Tier-IV-Level-65-Fall, Soulbound-NBT-Reload, leere Rüstung/keine XP-Verdoppelung und geschedulter Torch-Despawn darf keinen zwischenzeitlich gesetzten fremden Block löschen. **Noch nicht ausgeführt.** |
| `v214_cp11_historical_mana_armor_repair.py` | Behebt den falschen Upstream-Mechanismus: die MageArmor-ItemTicker reparierten **auch Inventaritems**, und das viel zu schnell gegen 5–10 Mana pro Punkt. Nun ausschliesslich **getragene Rüstung**, echte historische Materialsätze mit fraktionalem Mana/Tick und geführter Reparaturbank, **25 % Mana-Rabatt bei vier zusammenpassenden AM-Teilen**. Mage `0.055588625/0.06670635` und Battlemage/Guardian-Unique `0.31034125/0.2464095` (Kosten/Reparatur pro Tick) direkt aus Originalmaterial. Außerdem Original-`ArmorEventHandler.doXPInfusion`-Zufallsformel für Treffer/Kills statt der alten konservativen approximierten XP-Faktoren; `Config.SERVER.CP11_ARMOR_XP_FACTOR` als konfigurierbare Einstellung (1.0 als angenommener Default; historischen Benutzer-Configwert prüfen). |
| `v215_cp11_passive_repair_gametests.py` | **3 weitere GameTests:** exakte 25%-Fullset-Gebühren, NBT-Roundtrip des partiellen Reparaturbanks und exakte Tier-IV-Level66-Kosten. Gesamter CP11-Testbestand jetzt **67 definiert, 0 ausgeführt**. |

**Neuer Final-Source-Gate:** `arsmagica-fixes/test_v215_cp11_final_source_gate.py` prüft Quellcode-/Registrierungs-/Assets-/Wirkungs-/67-Test-Invarianten. **Auch dieser Prüfer wurde nur geschrieben, nicht ausgeführt.** Seine Ausgabe `cp11_v215_final_source_evidence.json` entsteht erst bei echter Ausführung im vollständigen Upstream-Checkout.

### Die 32 Originalfähigkeiten und zuständige Laufzeitpfade

| Server-Dispatcher | Fähigkeiten |
|---|---|
| `AbilityHandler` (22) | `FIRE_RESISTANCE`, `FIRE_PUNCH`, `SWIM_SPEED`, `ENDERMAN_THORNS`, `RESISTANCE`, `HASTE`, `FALL_DAMAGE`, `JUMP_BOOST`, `FEATHER_FALLING`, `GRAVITY`, `FROST_PUNCH`, `SLOWNESS`, `SPEED`, `STEP_ASSIST`, `THORNS`, `SMITE`, `NAUSEA`, `MANA_REDUCTION`, `CLARITY`, `MAGIC_DAMAGE`, `POISON_RESISTANCE`, `ENDERMAN_PUMPKIN` |
| `TickHandler` (10) | `WATER_DAMAGE_FIRE`, `NETHER_DAMAGE_WATER`, `FROST_WALKER`, `WATER_DAMAGE_LIGHTNING`, `SATURATION`, `NETHER_DAMAGE_NATURE`, `REGENERATION`, `NIGHT_VISION`, `LIGHT_HEALTH_REDUCTION`, `WATER_HEALTH_REDUCTION` |

Die einzelnen 32 Live-Registry-GameTests sind **keine vollständige Effektmatrix im Survival**. Hierfür sind pro Fähigkeit positive/negative Tiefe-Schwellen, Tag-/Biom-/Elementumstände, Server-Neustart, Player-Clone und PvP-/Multi-Mod-Konflikte für CP15 erforderlich.

### Reale 14 Infusionsnamen und Original-Klassen
Die CP5-Maschine verarbeitet die 14 bestehenden IDs mit den historischen Slots: `wtrbrth`, `freedom`, `fireprot`, `fallprot`, `recoil`, `highjump`, `lightstep`, `lifesave`, `healing`, `hungerup`, `wtrwalk`, `minespd`, `swimspd`, `dispel`. Event-Wirkungen sind als Code vorhanden; ursprüngliche Magier-Torch-Textur/GUI-Beleuchtung/HUD CP14, sämtliche Timing-/Kollision- und Cooldown-Liveprüfungen CP15.

### Automatisierte Tests und Integration
- **11 GameTests** v2.05/v2.07 + **47** v2.11 + **6** v2.13 + **3** v2.15 = **67 CP11-Methoden definiert**; **0 auf v2.15 bestätigt gelaufen**.
- In CP7–CP10 waren zuvor **68 Methoden definiert**; CP7–CP11 kumuliert **135 GameTests definiert**, ohne CP0–CP6. Keine davon wurde durch diesen Chat tatsächlich gestartet.
- Beide GitHub-Workflows `.github/workflows/arsmagica-legacy-integration.yml` und `.github/workflows/arsmagica-startup-diagnostics.yml` enthalten die Patches v2.02–2.15 in Reihenfolge **nach CP10 v2.01**, mit Python-Syntaxstufe und Abschluss-Source-Gate. Workflows bleiben `workflow_dispatch`-only. Der alte unbedingte CP7-v139-Doppelpatch ist in beiden Workflows weiterhin entfernt.
- **Kein** Forge-Compile, kein Spielstart, kein Dedicated Server, keine erfolgten GameTests, kein veröffentlichter finaler JAR-Download.

### Unvermeidbare Abnahmepunkte
1. Alle Source-Patches 0–11 gegen echten Upstream-Checkout anwenden; Python 3 Script-Compile, `test_v215...` statischen Gate **wirklich laufen lassen**; Drift/fehlende APIs beheben; Java 17 Forge 47.4.10 Client/Dedicated Server tatsächlich starten.
2. **67/67 CP11 Forge-GameTests** ausführen, Regressionen der Vor-CPs wiederholen, plus aktive 32× Affinity-Verhaltensmatrix, 14× Imbuement-Proc-/Cooldown-/Slot-/Rüstungsschadentest in Survival.
3. Besonders Lebensrettung und Soulbound unter KeepInventory, Gravestone/Corpse/Backpacks, Save/Reload, 2 Spielern und Logout während Death-/Inventory-Migration auf Duplikate und Itemverlust testen.
4. Original-Lichtblock statt Vanilla-Torch-Skin, historischer Earth-Guardian-Armor-HUD-16-Wert, opt-in Lava-Umwandlung gegen Claims/Modblöcke, Spezialanimationen/Sounds und Gui CP14.
5. Später finaler CP15 Release-Gate + vollständiges Minecraft-1.20.1-Modpack (40+ Mods) + tatsächliche JAR erst bei getesteter Gesamtmod.

**Abschlussdefinition:** `CP11 SOURCE-CLOSED v2.15` = die historisch identifizierten CP11-Funktionspfade haben Quellcode, Quellcode-Gate, Ressourcen und Testdefinitionspunkte. Es bedeutet **NICHT** `CP11 DONE` im Release-Sinn. Geplant ist danach **CP12 – Fortbewegung und Originalutility-Blöcke**.
