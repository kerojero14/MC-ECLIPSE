# Ars Magica Restored — sechs Checkpoints für Originalmechaniken

Ziel: Minecraft 1.20.1, Forge 47.4.10, Java 17. Mod-ID: arsmagicalegacy.

**Definition von „fertig“:** Gegen historischen Ars Magica 2 Quellcode geprüft, tatsächlich implementiert, mit positiven und negativen Tests bestätigt, JAR kompiliert und in einer echten Minecraft-Welt getestet. Kompilierung oder ein grüner „runClient“-CI-Schritt genügen allein nicht. Der GUI-Probe-Lauf endet nach 300 Sekunden (Exit 124), sein Workflow gibt trotzdem Exit 0 zurück.

| CP | Bereich | Abnahmekriterien | Stand v0.45 |
| --- | --- | --- | --- |
| CP1 | Spell-Crafting-Grammatik und Altar | Jede Shape-/Component-/Modifier-Stufe gegen Original prüfen; Reihenfolge von Principum/Terminus, Mana/Burnout, Reagents, Altar Power, Runen, Pergament, Buchsperren, Reload und Fehlversuche ohne Zutatenverlust; alle Datenrezepte in Vergleichsmanifest | Teilbereiche seit v0.36–v0.44; 1:1-Abgleich offen |
| CP2 | Binding und gebundene Items | Sechs Original-Catalysts: Axt, Pickaxe, Schwert, Schaufel, Hacke, Bogen. Keine Duplikation; Attribute, Haltbarkeit, Zauberübernahme, Inventar-, Tod- und GUI-Verhalten | Teilimplementierung; nicht abgenommen |
| CP3 | Summoning und Phylactery | Phylactery, Default-Mob, Dauer, Owner/Fraktion, Limit, Chunk-Reload, Besitzer-Tod, eigenes Friendly-Fire, Specials | v0.45 ergänzt Owner-/Ally-Schutz und Summon-auf-Summon-Abweisung; Sondermobs und realer End-to-End-Test offen |
| CP4 | Flicker/Habitat und Automation | Alle 13 Operatoren mit historischem Originalcode vergleichen: Materialfluss, Energie, Filter, Inventare/GUI, Redstone, Persistenz, kein Duplizieren | 13 Operatoren angelegt, End-to-End-Tests offen |
| CP5 | Teleportation und Rituale | Blink, Recall, Transplace; Astral Distortion, ServerPlayer-Sync, sichere Zielprüfung, Marks pro Caster, Keystone-Rituale | v0.42–v0.45 verbessert Blink/Recall/Transplace; ursprüngliche Caster-Marks und Keystone-Rituale offen |
| CP6 | End-to-End / Release-Gate | Automatische und manuelle Szenarien in Survival/Creative/Multiplayer, Client+Server, Save/Reload, HUD, GUI, Sound, Texture, Crashlogs. Keine Release-Freigabe ohne Nachweis | Offen |

## Technische Integration

Die Source-Patches werden im Forge-Build auf die 1.20.1-Basis in aufsteigender Version angewendet. Die Version v0.45 erweitert v0.44 und erhält die Mod-ID arsmagicalegacy. Die Erweiterungen liegen in einer PR-Kette (#5 -> #7 -> #8 -> #9) und nicht in main.

## Herkunft und Prüfbarkeit

Original-Referenz: Mithion/ArsMagica2 (Summon, Recall, Transplace, Binding, Flicker).
Forge-Basis: MinecraftschurliMods/Ars-Magica-Legacy, version/1.20.1.
Build-Patches: arsmagica-fixes/v037_original_spell_shapes.py bis arsmagica-fixes/v045_spell_mechanics.py.

**Ausdrücklich NICHT als vollständig abgenommen:** originale Spezialkreaturen und Rituale, Keystone-Portale, alle Fähigkeiten/GUI-Kombinationen, Multiplayersynchronisierung sowie tatsächliche Survival-Tests. Jeder CP wird erst nach Tests auf „abgeschlossen“ gesetzt.
