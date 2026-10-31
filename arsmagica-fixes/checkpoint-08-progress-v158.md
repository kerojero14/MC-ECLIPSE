# CP8 – Fortschritt v1.58 (29. Oktober 2026)

**Status: Quellcode-Implementierung fortgesetzt, CP8 NICHT abgenommen.**
**Ziel:** Minecraft 1.20.1, Forge 47.4.10, Java 17, `arsmagicalegacy`.
**Keine GitHub Actions gestartet; weder Java kompiliert noch GameTests / Survival / Multiplayer ausgeführt.**

## Neue Patchfolge seit v1.54
1. **v1.55 – tatsächliches Staff-Channeling:** `EclipseSpellStaffItem` unterstützt jetzt nicht nur sofortige, sondern auch fortlaufende Zauber über `startUsingItem` / `onUseTick`. Jeder Cast läuft nur serverseitig; jeder erfolgreiche Tick wird separat bezahlt. Ein fehlgeschlagener/abgebrochener Tick verbraucht weder Energie noch Reagenzien. `consume=false` bei `ISpell.cast` erfordert den **expliziten** Reagenztest und -verbrauch, nun ergänzt. Null/fehlendes Lade-NBT erzeugt keine freie Ladung mehr. Sneak + leere Nebenhand lädt pro Benutzung bis zu 100 Mana aus echter Spielermana 1:1 auf; Sneak + gültiger Spell bindet weiterhin einen Spell.
2. **v1.56 – die drei übrigen alten Ziel-Filter-Foci:** `player_focus` (`Player`), `creature_focus` (`PathfinderMob`, aktuelle Annäherung an historisches `EntityCreature`), `item_focus` (`ItemEntity`). `EclipseAuxFocusItem.matches(ItemStack, Entity)` unterstützt diese sowie Monster Focus (`Enemy`) und gibt für Maschinen-Foci false zurück. Alle drei haben Registry-Einträge und Creative-Sichtbarkeit. Die visuellen Modelle sind **explizite temporäre** Vanilla-Sprites. Keine erfundenen Survival-Rezepte: insbesondere die älteren öffentlich zugänglichen 1.7.10-Rezeptdefinitionen enthalten teils fehlende Symbolbelegungen und müssen erst mit der 1.10.2-JAR abgeglichen werden.
3. **v1.57 – vier Forge GameTests _definiert_, nicht ausgeführt:** korrekte Player/Creature/Item/Monster-Ziele, Maschinen-Focus ist kein Entity-Filter, kein freier Staff-Charge durch fehlendes NBT, Spell-Item-Serialisierungs-/Kopiertest.
4. **v1.58 – echter Magitech Staff:** separates `spell_staff_magitech` als serverseitiges Diagnosewerkzeug für die bereits in CP4 restaurierte Mana Battery und Essence Conduit. Zeigt vorhandene Etherium-Ladung, Typ, Verbindungszahl, Redstone-Aktivität bzw. Relay-Status; verbraucht keine Energie und lädt keine fremden Chunks. Eigenes historisches öffentliches Rezeptmuster `" GT"/"G G"/"GG "`, Goldnuggets und Topaz, als 1.20.1-Rezept registriert. Das 1.10.2-Originalrezept ist noch gegen die konkrete Benutzer-JAR abzugleichen. Magitech Staff besitzt vorläufige Blaze-Rod-Grafik, **keine Originaltextur**.

## Integrität von früheren Arbeiten
- CP3 v0.83 hatte bereits fünf Original-Foci samt PNGs/Rezepten. In korrigiertem CP8 v1.51 wurden diese **nicht** doppelt registriert. v1.52 ergänzt Charge Focus für existierende CP5 Calefactor/Arcane Reconstructor-Effekte. v1.53/v1.54 ergänzt Staff-Varianten/Creative.
- Bound-Waffen/Werkzeuge aus CP2 werden nicht erneut registriert.
- CP7 bleibt Source-Checkpoint v1.50; 27 CP7 Forge GameTests sind definiert. Zu CP8 kommen vier neue = **31 relevante definierte, 0 hier bestätigte ausgeführte** GameTests (ohne historische weitere CP1–6-Tests mitzurechnen).
- Statischer Quellcode-Prüfer: `test_v158_cp8_focus_staff_source_gate.py`. Er wurde in beide weiterhin **nur manuell ausführbaren** GitHub Workflows eingetragen, aber nicht ausgeführt.

## Offen für CP8-DONE
- Erfolgreiche Anwendung der gesamten Patchkette, Forge 47.4.10 Java 17 Compile, Start von Client und Dedicated Server.
- Vier CP8 GameTests, 27 CP7 GameTests, Reagenz-/Mana-Negativfälle, Channel-Start/Stopp und Server-/Client-Synchronisierung.
- Echtes Magitech-Staff-Rezept der konkreten 1.10.2-JAR, original Staff- und Filter-Focus-Texturen/Animationen, Staff-Energiebalancing (aktuelle Kapazitäten 500/1000/2000 sind provisorisch).
- Wirkliche Ziel-Filter-Verbraucher (z.B. historisch korrektes Maschinen-/Sensorinventar, wo vorhanden); `matches` liefert funktionierende Selektionsprädikate, aber die Sensor-/Operator-Integration ist **noch nicht** bewiesen.
- Endgültige Bound Shield/Hoe/Bow-/PvP-/Save-Load-/Death-/Reconnect-Tests, echtes Spiel-Setup, letzte JAR.

**Keine Aussage über tatsächliche Spielbarkeit von v1.58:** SOURCE only.
