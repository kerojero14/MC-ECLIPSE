# CP14 – HUD, Guardian-Heilanimation, Broom/Sled, historische Sounds – v2.74

**Aktualisiert:** 31.10.2026 · **Ziel:** Minecraft 1.20.1 / Forge 47.4.10 / Java 17  
**Repository:** `kerojero14/MC-ECLIPSE`, Branch `audit/arsmagica-v080-cp3-survival-acceptance`  
**Historische Referenz:** Benutzer-JAR `ArsMagica2-1.10.2-1.5.1-19.jar`; SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

**Status: CP14 QUELLCODE v2.74, PARTIAL. 12 CP14-Skripte v263–v274 im Workflow. 14 Forge-GameTest-Methoden definiert, 0 nachweislich ausgeführt. Kein erfolgreicher Java17-Forge-Build oder neuer Mod-JAR-Kandidat.**

## Neue Änderungen nach v2.69

| Patch | Echte Änderung | Prüfstatus |
| --- | --- | --- |
| `v270_cp14_original_mana_burnout_hud.py` | Originale **Mana_Bar 219×219, Mana_Level 210×210, Fatigue_Bar 219×219, Fatigue_Level 210×210** aus der verifizierten Benutzer-JAR extrahierbar; die Originalgrafiken besitzen ihren sichtbaren Balken in den oberen 34/62/58 Sprite-Zeilen. **ManaHUD** und **BurnoutHUD** nutzen jeweils eigene Original-Hintergründe und -Füllbilder, behalten die konfigurierbaren BetterHudLib-80×10-Anker. Die allgemeine Balkenbreite wird gegen NaN/Inf/negativ/über-max abgesichert; keine negative Spritebreite bei leerem Balken. Wenn die Original-JAR beim Build nicht angegeben ist, erstellt der Patch deklarierte Fallback-PNGs; keine erfundene 1:1-Parität. | Quellcode gespeichert, kein Screenshot/Forge-Test. |
| `v271_cp14_hud_math_gametests.py` | Rein serverkompatibles `EclipseCP14MeterMath` für clamped fractions und HUD-Pixelbreiten; keine Client-Imports in Server-GameTests. **6 Forge-GameTests**: halber Balken, überhöhte Burnout-Werte, Maximum 0, negative Werte, NaN/Infinity, ungültige Breiten. | Sechs Methoden deklariert; 0 ausgeführt. |
| `v272_cp14_life_guardian_heal_cast_animation.py` | Bestehender Life Guardian hatte ausschließlich `animation.life_guardian.base` ohne eigene Zauberpose. Der alte `HealGoal` nutzt `AbstractBoss.Action.CAST`. Es ist nun ein echter Action-AnimationController und `animation.life_guardian.cast` in GeckoLib enthalten; der Körper hebt sich beim Heilen, und **vier magische Ringe** kippen/pulsieren. Die Keyframes verwenden **ausschließlich im Modell vorhandene Bones** (body, circle_north/east/south/west); die Base-Rotation bleibt. Original-JAR enthält keine exakten GeckoLib-Bone-Animationen: Das ist eine **originalinspirierte 1.20.1-Animation**, nicht historische 1:1-Keyframe-Parität. | Neues Life-CAST-Keyframe-JSON, nicht im Client abgespielt. |
| `v273_cp14_magic_broom_air_sled_animations.py` | Beide Transport-Entities, Renderer, Models und Texturen existierten bereits aus CP12. **Magic Broom** bekommt Schwebe-Höhe, leichte Seitenneigung und Geschwindigkeitseinfluss. **Air Sled** bekommt geschwindigkeitsabhängige, gegenläufig rotierende Kerne und Leichtschweben. Reine **clientseitige Modell-Knochenanimation** aus bereits synchronisierter Bewegung, **keine Änderung von Flug-Physik, Hitbox oder Netzwerk**. | Quellcode gespeichert, kein visueller Spieler-Test. |
| `v274_cp14_original_guardian_spell_sound_map.py` | Umfassende Zuordnung zwischen modernen **70 SoundEvents** und ursprünglichen **89 SoundEvents/110 OGG-Dateien** der Benutzer-JAR. Beim Build **mit** `AM2_ORIGINAL_JAR`: Abgleich und Kopieren aller semantisch zuordenbaren historischen OGG-Varianten in bestehende Minecraft-1.20.1-SoundEvents, inklusive Boss-Idle/Hit/Death/Attack, Zaubercasts/Loops, Ritual-/Altar-Ereignisse. Moderne SoundEvent-IDs bleiben erhalten und bereits registrierte drei CP14-Sounds aus v2.64 funktionieren. Ohne Original-JAR in CI: moderne OGGs bleiben **vollständig erhalten**, null behauptete Original-Sounds, kein defekter Pfad. Offene Original-Events werden in `cp14_v274_sound_crosswalk_evidence.json` offengelegt. | Quellcode vorhanden, Audio im gepatchten Forge-Client nicht angehört. |

Ein zusätzliches source-only Gate `test_v274_cp14_hud_animation_audio_source_gate.py` prüft vier Original-HUD-Sprite-Maße, Math-Sicherheit, LifeGuardian-Keyframes, GeckoLib-Bone-Referenzen **aller zehn** Guardian-Geo-Animation-Paare, Broom-/Sled-Knochenansteuerung, gültige Sounddateipfade/-Event-Referenzen und **14 Forge GameTest-Methoden** (v2.67 5 + v2.69 3 + v2.71 6). Dieser Gate wird erst im manuellen CI-Lauf ausgeführt.

### Separates, lokal geprüftes Minecraft-Client-Ressourcenpaket

**`MC_Eclipse_ArsMagica_CP14_GUI_HUD_Original_Sounds_v274.zip`** (ca. 3,73 MiB) wurde in dieser Session aus der verifizierten Benutzer-JAR gebaut.

* **13 exakte Original-PNGs:** 9 GUIs (Astral Barrier, 5 Maschinen, Crystal Marker, Flicker Habitat, Seer Stone) + 4 historische Mana-/Fatigue-HUD-Sprites.
* **78 originale, unterschiedliche OGG-Dateien**, deren alte Ereignisse auf **73 gegenwärtig relevante SoundEvents** (70 Upstream + 3 CP14-Maschinensounds) abgebildet sind. Die restlichen ursprünglich vorhandenen Sounds haben hier keinen gleichwertigen modernen registrierten Auslöser, sie sind **nicht** automatisch abgespielt.
* **Lokal erfolgreich geprüft:** ZIP-CRC, Minecraft-1.20.1 `pack_format=15`, SHA-256 der Original-JAR, 13 valide PNGs, 78 valide OGG-Header; **null** fehlende Sound-Dateireferenzen im erstellten `sounds.json`.
* Dies ist ein **Minecraft-Ressourcenpaket**, keine Forge-Mod-JAR; ohne passende CP14-Forge-Mod fehlen die drei neuen SoundEvents. Die Resourcepack-Datei kann in `resourcepacks/` liegen und höher als andere Ars-Magica-Packs aktiviert werden.

### Abgleich mit bisherigen CP14-Arbeiten

v2.63–v2.69 sind weiter Bestandteil der Build-Patchkette: echte Astral-GUI mit Radius/aktivem Zustand, Astral-/Everstone-Geräusche, dynamischer Everstone-Tarnrenderer, fünf Maschinenbildschirme, serverbestätigte Astral-Aura/Partikel, acht deklarierte GameTests. Vorhandene Seer-Stone-/Flicker-/Crystal-Marker-Originallayouts bleiben unverändert.

### Abnahmehindernisse (nicht wegerklärt)

1. **Wirklicher Java17/ForgeGradle-1.20.1-47.4.10-Build**, Minecraft-Dedicated-Server, **14 grüne CP14-GameTests**, sowie CP1–13-Regressionen fehlen. Das GitHub-Actions-Kontingent war erschöpft; Code im Workflow bedeutet kein nachgewiesener Testlauf.
2. **Manueller Minecraft-Client-Screenshot- und Animationslauf** nötig: Original-HUD 80×10, originale Maschinen-GUI-Koordinaten, LifeGuardian-Heal, Broom-/Sled-Reit-/Flugverhalten, Astral-Particle-Aura, Shader-/GUI-Scale-Modpack-Konflikte.
3. **Original-3D-Modell/Animationen** der 1.10.2-Wesen sind nicht vollständig 1:1; insbesondere bei Guardian-Hurt/Death-Pose, Flicker/Jars und Broom. Neupositionierung von Bones ist originalinspiriert.
4. Noch kein Nachweis, dass alle 110 historischen OGG-Dateien die ursprüngliche Playbacksituation haben; die Audio-Event-Matrix ist bestmöglich an **registrierte moderne Ereignisse** gebunden.
5. Zwei-Spieler-Survival-/Server-Neustart-Tests, CP13-Lücken und CP15-Release-Gate bleiben offen.

**Nächster CP14-Schritt:** Boss-Hit-/Death-Animationsphasen, Flicker-Visuals/Animationen und Oculus-/SpellBook-HUD-Fidelity sowie Live-Client-Test. **Noch kein CP14 DONE.**
