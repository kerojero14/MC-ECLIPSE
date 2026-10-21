# Ars Magica Restored — sechs Checkpoints für Originalmechaniken

Ziel: Minecraft 1.20.1, Forge 47.4.10, Java 17. Mod-ID: arsmagicalegacy.

**Definition von „fertig“:** Gegen historischen Ars Magica 2 Quellcode geprüft, tatsächlich implementiert, mit positiven und negativen Tests bestätigt, JAR kompiliert und in einer echten Minecraft-Welt getestet. Kompilierung oder ein grüner „runClient“-CI-Schritt genügen allein nicht. Der GUI-Probe-Lauf endet nach 300 Sekunden (Exit 124), sein Workflow gibt trotzdem Exit 0 zurück.

| CP | Bereich | Abnahmekriterien | Stand der Patchkette v0.61 (keine Release-Abnahme) |
| --- | --- | --- | --- |
| CP1 | Spell-Crafting-Grammatik und Altar | Reihenfolge Principum/Terminus, Mana/Burnout, Reagents, Altar Power, Runen, Pergament, Buchsperren, Reload und Fehlversuche ohne Zutatenverlust; historische Rezeptmatrix | v0.46–v0.47 Altar- und Rezeptkorrekturen; vollständige 1:1-Abnahme und echte Survival-Durchläufe offen |
| CP2 | Binding und gebundene Items | Original-Catalysts, Werkzeugzauber, Attribute, Drop/Tod, Sicherheit gegen NBT-Fälschungen und Duplikation | v0.48–v0.50 erweitert Binding und gebundene Werkzeuge; vollständige Interaktions-/Multiplayer-Abnahme offen |
| CP3 | Summoning und Phylactery | Phylactery, Dauer, Owner/Fraktion, 3er-Limit, Reload, Besitzer-Tod, Friendly-Fire und Spezialkreaturen | v0.51–v0.53 mit Battle Chicken/Hell Cow; v0.58 historischer 5-Block-Hell-Cow-Angriff ohne Manaentzug und aktives Feind-Monster-Targeting; vollständiger Multiplayer-/Survival-Test offen |
| CP4 | Flicker/Habitat und Automation | Alle 13 Operatoren mit Originalcode vergleichen: Materialfluss, Energie, Filter, Inventare/GUI, Redstone, Persistenz, kein Duplizieren | v0.55 Taktung/Animal-Schutz, v0.57 Packed Earth verbraucht echte Lager-Blöcke; reale Maschinen-End-to-End-Tests noch offen |
| CP5 | Teleportation und Rituale | Blink, Recall, Transplace, ServerPlayer-Sync, sichere Ziele, Marks pro Caster, originale Keystone-Rituale | v0.54 begrenzte Same-Dimension-Gateways; v0.59 persistente Original-Runenschlösser, Schlüsselabgleich im Spielerinventar und Schutz gegen Abbau. v0.60 ergänzt eine echte Keystone-Editor-GUI mit drei Rune-Slots als sichere Farbauswahl und benannte speicherbare/abrufbare/löschbare Presets (originale `Combination_i_*`-NBT-Namen). v0.61 ergänzt echte verschiebbare physische Runen-Slots (statt bloßer Farbwähler), Anbindung an RuneBagContainer mit originalem Item-NBT, Preset-Runen-Umordnung und eine getrennte Rezeptakel-Schloss-GUI mit 3 server-synchronisierten Runenanzeigen; restliche historische GUI-Optik, andere Keystone-Lockable-Blöcke, dimensionsübergreifende Reisen und Ritualparität fehlen |
| CP6 | End-to-End / Release-Gate | Automatische und manuelle Szenarien in Survival/Creative/Multiplayer, Client+Server, Save/Reload, HUD, GUI, Sound, Texturen, Crashlogs | v0.56 vier Forge GameTests, v0.58 drei und v0.59 vier und v0.60 vier und v0.61 drei weitere; bestehende upstream-GameTests für Skill-Unlocks und Bosse schlagen im v0.58 Diagnostiklauf fehl, deshalb kein Release; echte Netzwerk-Multiplayer-, Survival- und Release-Abnahme weiter offen |

## Technische Integration

Die Source-Patches werden im Forge-Build auf die 1.20.1-Basis in aufsteigender Version angewendet. Die neuere Restaurationslinie ist eine **gestapelte PR-Kette**: #5 -> #7 -> ... -> #16 (v0.53) -> #20 (v0.54) -> #21 (v0.55) -> #22 (v0.56) -> #23 (v0.57) -> #25 (v0.58) -> #26 (v0.59) -> #27 (v0.60) -> v0.61. PR #24 (v0.53.1) ist ein **separater Zweig**, dessen historische Hell-Cow-Korrekturen v0.58 integriert, ohne den v0.54–v0.57-Stand zu verlieren. `main` enthält diese Linie bis zur Integration nicht. Die Mod-ID bleibt `arsmagicalegacy`.

## Herkunft und Prüfbarkeit

Original-Referenz: Mithion/ArsMagica2 (Summon, Recall, Transplace, Binding, Flicker).
Forge-Basis: MinecraftschurliMods/Ars-Magica-Legacy, version/1.20.1.
Build-Patches: arsmagica-fixes/v037_original_spell_shapes.py bis arsmagica-fixes/v061_keystone_gametests.py (versionierte Zwischenstufen, über GitHub Actions aufgetragen).

**Ausdrücklich NICHT als vollständig abgenommen:** vollständige Original-Spezialkreatur-KI und Loot/Texturen, Keystone-Portale und Cross-Dimension-Rituale, alle Fähigkeiten/GUI-Kombinationen, Multiplayersynchronisierung sowie tatsächliche Survival-Tests. Eine erfolgreiche statische Sourceprüfung ist kein Beleg für die Funktion im Spiel. Jeder CP wird erst nach echten Tests als abgeschlossen markiert.


Ausführliche priorisierte Fortsetzungsplanung: [ROADMAP_ORIGINAL_RESTORATION.md](ROADMAP_ORIGINAL_RESTORATION.md).
