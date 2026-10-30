# CP14 – Original-GUIs, Sound, echte Everstone-Tarnung & Astral-Aura – v2.69

**Datum:** 30.10.2026 | **Branch:** `audit/arsmagica-v080-cp3-survival-acceptance` | **Forge 1.20.1 / 47.4.10 / Java 17**

**Status:** **CP14 PARTIAL – SOURCE-MILESTONE v2.69.** **7/7 Patches v263–v269 im GitHub-Workflow** und alle sieben Skriptdateien im Branch geprüft. **8 CP14 Forge-GameTests deklariert, null ausgeführt.** Forge-Build, Minecraft-Client, Dedicated Server und Grafikabnahme hier weiterhin nicht testbar.

## Echte Patches dieser Runde

| Version | Umgesetzter Funktions-/Asset-Code |
|---|---|
| **v2.63** | Ersetzt das unpassende Vanilla-54-Chest-Astral-Fenster durch GUI mit echten Originalslot-Koordinaten, aktiv-/radiusbezogener Anzeige und eigener 16×16-Rune-Blocktextur. Entweder exakte Original-1.10.2-GUI per `AM2_ORIGINAL_JAR` oder kenntlich gemachter generierter Arcane-Fallback; GUI-Menus/Server-Authorisierung bleiben vorhanden. |
| **v2.64** | Registriert und spielt echte serverseitige `SoundEvent`s für Astral-Barriere-Aktivierung, Teleport-Abwehr und Everstone-Wiederaufbau. Original-1.10.2 OGGs bei bereitgestellter Original-JAR; sonst gültige moderne Forge-Sound-Event-Aliase. |
| **v2.65** | **Client-BlockEntityRenderer** für echte, gespeicherte und gesyncte Everstone-Tarnblockzustände. Zeichnet nicht zusätzlich den Everstone-Würfel, vermeidet Z-Fighting; deaktivierte Tarnung zeigt Originaltextur. Kollisions-/Redstone-Logik bleibt serverseitig. |
| **v2.66** | Fünf echte Maschinen-GUI-Sprites unter den bestehenden Sicherheits-Slots: Magician’s Workbench, Calefactor, Arcane Deconstructor, Armor Imbuer, Essence Refiner. Original-Assets aus verifizierter User-JAR oder klar deklarierter generierter 256×256-Ersatz. |
| **v2.67** | **5 CP14-Forge-GameTests** + striktes Source/Asset-Gate (Datei-PNG-Header/Dimension, keine toten Sound-Aliase, BER-Registry, bestehende Seer/Flicker/Crystal-Original-Sprites). |
| **v2.68** | **Wichtiger UI-Fix:** Astral-Barriere-Aktivzustand wird für GUI/Partikel über `cp14AstralActive` im BlockEntity-`getUpdateTag` an Clients geschickt; niemals `saveAdditional` ins Welt-Save geschrieben (kein Gratisstrom bei Restart). Leichte clientseitige ringförmige **Runen-Partikelanimation** im echten Fokus-Radius 5/10/15, nur bei aufgeladenem, aktivem Schutz und bewusst eingeschalteter Aura, max. acht Partikel pro 10 Ticks. |
| **v2.69** | **3 weitere CP14-Forge-GameTests** zur paketbasierten aktiven Anzeige, Restart-Persistenzsicherheit und Aura-Toggle-Synchronisation; zusätzlich `test_v269_cp14_astral_aura_source_gate.py`. |

## Original-Asset-Paket direkt für den Minecraft-Client

Mit der im Gespräch vom Nutzer bereitgestellten Original-1.10.2-JAR wurde **bereits eine echte Ressourcenpaket-ZIP** erzeugt:

`MC_Eclipse_ArsMagica_CP14_Original_Assets.zip` (rund 257 KB, ZIP-CRC überprüft).

Enthält exakt **9 originale GUI-PNGs** (Astral, fünf Maschinen, Crystal Marker, Flicker Habitat und Seer Stone), **3 Original-OGGs** (Gateway Open, Rune Cast, Reconstructor Complete), SoundEvent-Remapping, `pack.mcmeta` für Minecraft 1.20.1 (`pack_format=15`) und SHA-256-Metadaten. **Keine Forge-Mod-JAR.** Im Chat ist ein geprüfter lokaler Downloadlink vorhanden.

Die Herstellung kann durch `arsmagica-fixes/build_cp14_original_resourcepack.py` auf jedem eigenen Rechner mit **derselben SHA-256-geprüften Benutzer-JAR** reproduziert werden. Absichtlich keine Original-Binary-Assets in GitHub committed und keine unbelegten Originalgrafik-Ansprüche für CI-Fallback-Screens.

## Original-Abgleich und noch offene CP14-Arbeit

- Original-JAR: **1.047 PNG** und **110 OGG**. Moderner Upstream: **78 OGG**, mehrere ältere GUIs und zehn GeckoLib Guardian-Geoassets. Die Anzahl unterschiedlicher OGG-Dateien allein sagt nichts über das noch offene Event-Mapping.
- Bereits korrekt vorhandene Seer-Stone-, Crystal-Marker- und Flicker-Habitat-Original-GUIs wurden nicht überschrieben.
- Die **8 neuen CP14 GameTests sind nicht gestartet**. Das Source-Gate überprüft Quelltext und Assets, **keine** echte Java-Kompilierung oder Client-Aura.
- **Nächster CP14-Schwerpunkt:** Original-HUD (Mana/Burnout/Spell-Icons), Boss-Angriffs-/GeckoLib-Animationsabgleich, Broom/Air-Sled/Flicker-Modelle und Partikel, restliche historischen GUI-Abläufe (Oculus/Inscription/SpellBook) und die restlichen Original-110-Sounddateien gegen SoundEvents prüfen.
- Originale 1:1-Visuelle Abnahme braucht eine reale Minecraft-1.20.1-Client-Session (Auflösung, GUI-Scale, Inventar-Klicks, aktive Etheriumquelle, Block-Renderer, 2 Spieler).
- Forge-Gradle-/Dedicated-Server-Abnahme bleibt abhängig von Java 17 und vollständigem Checkout. Früher erschöpfte GitHub-Actions-Kontingente sind keine erfolgreichen Tests.
- Erst erfolgreicher Build, 8 tatsächlich bestandene CP14 GameTests + echte Client-/MP-Tests erlauben einen späteren CP14-`DONE`-Haken.

### Lokale Reproduktion mit exakten Original-Grafiken

```bash
export AM2_ORIGINAL_JAR="/pfad/zu/ArsMagica2-1.10.2-1.5.1-19.jar"
python3 arsmagica-fixes/build_without_actions.py --reset-upstream --gametest
```

Ohne diese Umgebungsvariable baut die neue Workflow-Stufe **funktionale Ersatzgrafiken und vorhandene Sound-Aliase**; die separaten Original-Asset-Resourcepack-Bytes können später ohne Neubau über den Minecraft-Client geladen werden.

**Keine fertig getestete CP14-JAR; CP14 bleibt PARTIAL v2.69.**
