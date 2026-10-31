# CP14 – Bossreaktionen, Cast-Animationen & vollständiges Legacy-Audio-Paket – v2.77

**Datum:** 31. Oktober 2026 | **Version:** 1.5.0-restored.277 (geplanter Patch-Build)  
**Ziel:** Minecraft 1.20.1 / Forge 47.4.10 / Java 17  
**Repository/Branch:** `kerojero14/MC-ECLIPSE` / `audit/arsmagica-v080-cp3-survival-acceptance`  
**Historische Quelle:** vom Benutzer gelieferte `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

**Status: CP14 PARTIAL – SOURCE v2.77.** Alle drei neuen Patches v275–v277 wurden in den GitHub-Workflow eingetragen; nach der bisherigen v263–v274-Kette nun **15 CP14-Patches v263–v277**. **14 CP14 Forge-GameTests sind bislang definiert; kein neuer Lauf belegt.** Kein bestätigter Java17-Forge-Build und keine bestätigte Client-Animation.

## Neue CP14-Implementierungen nach v2.74

| Patch | Inhalt | Was wirklich geprüft ist |
|---|---|---|
| **v2.75** `v275_cp14_fire_ender_real_cast_animations.py` | Echte GeckoLib-Keyframes für vorher **vollständig leere** `animation.fire_guardian.cast`- und `animation.ender_guardian.cast`-Clips. Bewegungen für bestehende Arme/Köpfe/Körper und beim Ender Guardian äußere Flügel, 1,5 Sekunden wiederholbare Animation. Bereits registrierte `Action.CAST`- und `Action.LONG_CAST`-Controller spielen genau diese Namen. | Das Patchskript prüft alle verwendeten Bone-IDs gegen die jeweiligen `geo.json`-Modelle und verlangt **zwei** bereits bestehende Cast-Controller pro Boss. Keine Behauptung von Forge-/Spieltest. |
| **v2.76** `v276_cp14_ten_guardian_hit_death_animation_controllers.py` | Für **alle zehn Guardian-Bosse** neue `hurt`- und `death`-Clips mit Körper-Reaktion, Rückstoß, Zusammensacken/Seitneigung. Ein GeckoLib-Reaktionscontroller pro Guardian arbeitet mit den im Basis-Entity-Protokoll bereits vorhandenen `hurtTime`/`deathTime`-Zuständen; die bisherigen Attack-/Base-Controller bleiben unverändert. **Kein** Eingriff in Kampf-KI, Hitbox, HP, Drop-Tabellen, Timer oder Server-Damage-Logik. | 10 × 2 = **20 neue** benannte Modellreaktionen. Die ursprüngliche 1.10.2-JAR enthält keine 1.20.1-GeckoLib-Keyframes; die Animationen sind **originalinspiriert, nicht bytegleich**. Für sofortige `kill()`-Entfernung bleibt die visuelle Verweildauer eine ungelöste Abnahmefrage. |
| **v2.77** `v277_cp14_guardian_animation_source_gate.py` | Fail-closed SOURCE-Prüfung: Alle zehn Java-Guardian-Klassen haben ihren Reaktionscontroller; alle zehn `hurt`-, zehn `death`- und zwei reparierten Cast-Clips haben echte Keyframes, ausschließlich vorhandene Geo-Bones, endliche Vektoren und korrekte Dauer/Loopflags. Akzeptiert beide echten GeckoLib-Datenformen (konstante `vector`-Werte sowie zeitindexierte Keyframes). Erzeugt `cp14_v277_animation_source_evidence.json`. | **Source-Gate im GitHub-Workflow eingetragen, noch nicht ausgeführt.** Ein JSON-Gate ist kein Ersatz für eine echte Client-Aufzeichnung. |

## Bereits in v2.70–v2.74 übernommen und weiter gültig

- **Original-Mana-/Burnout-HUD** mit alten Sprites, begrenzten und gegen NaN/Infinity abgesicherten Balken, unverändert frei beweglichen BetterHudLib-Ankern, plus sechs GameTests zur numerischen HUD-Mathematik.
- **Life Guardian CAST/Heilpose** auf vorhandenen Knochen.
- **Magic Broom und Air Sled:** schwebende, geschwindigkeitsabhängige Modellanimationen ohne Serverflug- oder Inventaränderung.
- **v2.74 historischer SoundEvent-Crosswalk:** Registrierte moderne Sounds werden nur bei lokal bereitgestellter SHA-verifizierter Original-JAR durch echte historische OGG-Varianten ersetzt, andernfalls funktionieren moderne Sounds weiter. Bestehende drei CP14-Sounds bleiben erhalten.

## Neuer Download: alle 110 ursprünglichen OGG-Samples in einem 1.20.1-Ressourcenpaket

**Dateiname:** `MC_Eclipse_CP14_Original_GUIs_HUD_110_Sounds.zip`.  
Aus der dem Chat zur Verfügung stehenden Original-JAR erstellt und die fertige ZIP tatsächlich geöffnet/geprüft:

- **110/110** Original-OGGs mit geprüften `OggS`-Dateiheaders.
- **13** PNGs: neun originale historische Maschinen-/Utility-GUIs sowie **vier** echte Mana-/Fatigue-HUD-Sprites.
- **75 `sounds.json`-Einträge** zugeordnet; einzelne davon haben im gegenwärtigen 1.20.1-Mod noch **keinen registrierten SoundEvent** und bleiben daher ungenutzt. Alle Originaldateien sind trotzdem im Ressourcenpaket. Bereits vorhandene 1.20.1-SoundEvents bleiben die aktiven Auslöser.
- Verifizierte Original-JAR-SHA-256, überprüfte SHA-256-Summen aller **123 historischen Binärressourcen**, `ZipFile.testzip()` ohne CRC-Fehler und **0** fehlende Datei-Referenzen in den 75 Sound-Mappings.
- Kein Original-JAR in GitHub. Das neue standalone Script `arsmagica-fixes/build_cp14_complete_110_soundpack.py` erzeugt dieselbe Assetkategorie lokal erneut; es ist **kein Patch-Chain-Schritt**. Im Chat wurde die ZIP für den Benutzer als Download erstellt.

**Installieren:** ZIP **unentpackt** nach `resourcepacks/` für Minecraft 1.20.1 verschieben, im Client oberhalb konkurrierender Ars-Magica-Packs aktivieren. Das ZIP ist **keine Mod-JAR**, es enthält keine neuen SoundEvent-Registrierungen, Animationslogik oder Java-Mechaniken und repariert nicht selbst irgendwelche Gameplay-Bugs.

## Nächste CP14-Blocker

1. Vollständige GitHub-/ForgeGradle-Buildkette Java 17, **14 CP14 GameTests wirklich ausführen**, CP1–13-Regressionen und dedizierten Server prüfen; weiterhin **0 belegte** erfolgreiche Ausführungen dieser Patchgeneration.
2. Minecraft Client: Fire/Ender CAST und LONG_CAST tatsächlich auslösen; Guardian Hurt-/Death-Clips sichtbar abspielen; deren **Mischung mit bisherigen Attack-/Base-Controllern**, Boss-Sterbezeit und Z-Fighting testen. GUI-/HUD-Skalierung, Texturen, Platzierung, Sounds und Barriere-Aura kontrollieren.
3. Alle 110 Originalsounds **semantisch** gegen ursprüngliche Quellen vergleichen; fehlende Spiel-Events für Moo/Hecate/Summons einzeln registrieren und nur an echte Entities/Aktionen anbinden, keine erfundenen Auslöser.
4. Original-SpellBook-/Oculus-/HUD-Feinabgleich, Flicker-/Broom-/Sled-Client-Renderfälle, Shader/Modpack und zweispielerfähiger Survival-Restart.
5. CP13 verbleibende Weltgenerierungsprobleme und CP15 Release-Abnahme sind weiterhin unabhängig offen.

**Abnahmeentscheidung:** **CP14 NICHT DONE.** Staging-Version 2.77, echte Java17-/Minecraft-Laufzeit und finale Client-Abnahme fehlen.
