# CP14 – SpellBook-/Oculus-HUD-Abnahme, weitere GUIs – v2.82

**Datum:** 31. Oktober 2026  
**Minecraft 1.20.1 · Forge 47.4.10 · Java 17**  
**Repository:** `kerojero14/MC-ECLIPSE`, Branch `audit/arsmagica-v080-cp3-survival-acceptance`  
**Referenz:** Original `ArsMagica2-1.10.2-1.5.1-19.jar` (vom Benutzer geliefert)

**Status: CP14 QUELLCODE v2.82 – NICHT `DONE`.** Im Workflow **20 CP14-Patches v263–v282** in Reihenfolge, **20 Forge-GameTests definiert**, **0 für diese Patchgeneration ausgeführt**. Keine verifizierte v2.82-Forge-JAR oder Client-Abnahme.

## Neues Änderungspaket v2.78–v2.82

| Patch | Implementierung | Warum notwendig |
| --- | --- | --- |
| **v2.78** `v278_cp14_spellbook_hud_and_slot_safety.py` | SpellBook-HUD nutzt die schon konfigurierte **148×22**-GUI-Fläche nun ohne fehlerhafte `scale(0.75f)`. Acht aktive Zauberslots und Markierung werden in echter GUI-Skalierung gezeichnet. `SpellBookItem` normalisiert NBT-`SelectedSlot` mit `Math.floorMod(raw,8)` vor **allen** aktiven Schreib-/Leseoperationen, auch für negative/überhöhte Werte. `getSpell` verhindert `slot >= totalSize`, womit Slot 40 niemals gültig wird. ShapeGroup-HUD richtet sich nach `getGuiScaledWidth/Height` und nicht physischen Monitorpixeln. | Vorher konnten fremde/kaputte Save-Daten in SpellBook-Backup-Slots schreiben; die sichtbaren 111×16,5 Pixel füllten nicht das 148×22-HUD-Feld. Ausgeblendete/verschobene ShapeGroup-Icons bei höherer GUI-Skalierung. |
| **v2.79** `v279_cp14_occulus_gui_navigation_and_tab_safety.py` | Oculus-Tabs nach tatsächlicher Registry-`index()`-ID sortiert, aber sichtbare Seiten nach **Ordinalposition**, 16 pro Seite, **8 oben + 8 unten**. Kein `toArray()[tabIndex]` mehr; tatsächliches Skill-Tab über Registry-ID gesucht. `page` ist begrenzt, Buttons haben von Beginn die korrekte Sichtbarkeit, `activeTab` wird nicht zweimal beim ersten GUI-Init als Renderer registriert. Geschützte serverseitige Skill-Entscheidung und LearnSkillPacket **nicht verändert**. | Die alte Oculus-Oberfläche stapelte Tab 8–15 auf 0–7 und konnte bei zusätzlichen Modpack-Tabs oder nicht lückenlosen Registry-Indizes den falschen Tab anzeigen oder abstürzen. |
| **v2.80** `v280_cp14_spellbook_selection_gametests.py` | **Sechs** neue serververträgliche Forge-GameTests: negative Slot-Nummer, enormer NBT-Index, `Integer.MIN_VALUE`, Vorwärts-/Rückwärts-Wrap und exakte Grenze der 40-Item-SpellBook-Inventarstruktur. | Deckung gegen veraltete/manipulierte Save-Daten; diese Tests führen keine clientseitigen GUI-/Klick-/Pixel-Tests aus. |
| **v2.81** `v281_cp14_occulus_active_tab_highlight.py` | Der aktive Tab bekommt eine Markierung **an der tatsächlichen registrierten Position** (obere oder untere Reihe). Tabmarkierung auf ausgeblendeten Seiten wird nicht mehr auf der falschen sichtbaren Seite gemalt. | Vorher verwendete die Auswahlmarkierung immer `tab.index()%8` mit oberem Y-Wert und war bei unteren Tabs/weiteren Seiten falsch. |
| **v2.82** `v282_cp14_spellbook_occulus_source_gate.py` | Strikter Quellen-Gate mit 11 Checks für aktive/Backup-SpellBook-Slots, HUD-Skalierung, ShapeGroup-Anker, Oculus-Pagination/Index-Fallback, korrekte Position der aktiven Markierung, Mauskoordinatensystem und **20 CP14-GameTest-Methoden**. Generiert `cp14_v282_spellbook_occulus_source_evidence.json` und erhöht bei bestandenem Source-Gate die geplante Build-Versionsnummer von v2.81 auf v2.82. | Gate ist **im Workflow registriert, noch nicht ausgeführt**. Es ist keine Bestätigung eines kompilierten Forge-Clients. |

### Präzise Source-Ankerprüfung

- Die sieben Substitutionen aus v2.78 wurden einzeln mit dem offiziellen 1.20.1-`SpellBookItem`, `SpellBookHUD` und `ShapeGroupHUD`-Quelltext abgeglichen: **7/7 eindeutige Anker**.
- Die neun mehrzeiligen Substitutionen aus v2.79 wurden in definierter Reihenfolge simuliert, und die vier v2.81-Oculus-Substitutionen zusätzlich mit dem resultierenden Quelltext abgeglichen: **alle eindeutigen Anker vorhanden**.
- **Diese Ankerprüfung ist keine Patchausführung auf einem vollständigen modifizierten Upstream-Checkout**: Forge-/Client-/Laufzeiteffekte können sich unterscheiden.

## Stand der bisherigen CP14-Abschnitte

- **v2.63–v2.69:** Astral-Barriere mit echtem GUI/Aura-Clientzustand, drei Soundereignissen, fünf Maschinen-GUI-Backdrops, Everstone-BlockEntityRenderer, acht Forge-GameTests.
- **v2.70–v2.74:** historische Mana-/Burnout-HUD-Sprites, sechs HUD-Mathematik-GameTests; Life-Guardian-Heil-/CAST-Keyframes; Magic-Broom-/Air-Sled-Animationen; Original-SoundEvent-Zuordnung nach 1.10.2.
- **v2.75–v2.77:** echte Fire-/Ender-Guardian-Cast-Keyframes und Hit-/Death-Keyframes für alle zehn Guardian-Bosse, jeweils nur validierte Modellknochen, source-only geprüft.
- **v2.78–v2.82:** SpellBook-NBT-/HUD- und Oculus-GUI-/Tab-Reparaturen; sechs GameTests. Insgesamt **20** CP14-GameTests, **0** nachweislich ausgeführt.
- Ein **separates Minecraft-1.20.1-Ressourcenpaket**, erzeugt aus der benutzereigenen Original-JAR, enthält **110 historische OGG-Dateien, neun Original-GUIs und vier originale HUD-PNGs**. **Nicht** als spielbare Forge-JAR interpretieren. Das reproduzierbare GitHub-Script heißt `build_cp14_complete_110_soundpack.py`.

## Was noch zum Abschluss von CP14 und Spielbarkeit fehlt

1. **Echte Java-17-ForgeGradle-Kompilierung, 20 bestandene CP14 GameTests und CP1–13-Regressionssuite**, Dedicated Server startbar und ResourcePack-Assets ladbar. Beim vorliegenden GitHub-Actions-Limit wurde kein neuer Lauf gestartet.
2. **Echter Minecraft-Client mit mehreren GUI-Skalierungen**: SpellBook-HUD/ShapeGroup-HUD, Oculus >8/>16 Tabs, Maus-Hover, Tab-Wechsel, Schiebefenster-Scroll, Inscription-Table-Result und Arcane-Compendium-Navigation.
3. **Boss- und Flicker-Visuelle Abnahme**: Renderer/Hurt-/Death-/Cast-Animationslayer, Flicker-/Jar-Frames, Fluggeräte-Modelle, Client-Partikel. Insbesondere `kill()` bei manchen Bossen entfernt Entities sofort – Todesanimation wird möglicherweise nicht sichtbar; daher noch kein erfolgreicher Clip-Playback-Nachweis.
4. **Originalsound-Semantik**: 110 Original-OGGs sind erhalten, aber nicht alle besitzen gleichwertige moderne Eventauslöser. Event-zu-Event-Spieltests und Klangabgleich offen.
5. Zwei echte Spieler, Multiplayer-Transport/Permissions, Chunk-Unload/Reload, World Save/Reload, neue Worldgen-Chunks, 1.20.1-Modpack-Kompatibilität, **CP15** Release-Candidate und **spielbare JAR**.

**Entscheidung: CP14 v2.82 SOURCE-PARTIAL, nicht `DONE` und keine bestätigte spielbare Mod-Version.**
