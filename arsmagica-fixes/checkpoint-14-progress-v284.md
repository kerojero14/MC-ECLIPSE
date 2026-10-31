# CP14 – Oculus live, SpellBook-Sicherheit und HUD-Abgleich – v2.84

**Datum:** 31. Oktober 2026  
**Minecraft:** 1.20.1 · Forge 47.4.10 · Java 17  
**Repo:** `kerojero14/MC-ECLIPSE`  
**Entwicklungsbranch:** `audit/arsmagica-v080-cp3-survival-acceptance`

**Status: CP14 SOURCE-MILESTONE v2.84 – PARTIAL, kein erfolgreich kompilierter/gespielter v2.84-Build.**

## Was ist neu?

**v2.78–v2.82 (vereinheitlichte CP14-Baseline):** 
- `v278_cp14_spellbook_hud_and_slot_safety.py`: SpellBookHUD in den vorgesehenen **148×22 GUI-Pixeln**, acht aktiv castbare Slots und 32 reine Backup-Slots; alte/defekte `SelectedSlot`-NBT wird per `Math.floorMod` sicher auf 0–7 normalisiert; ungültiger `getSpell(book,40)` ist aus der Container-Größe ausgeschlossen. ShapeGroupHUD berücksichtigt die tatsächliche GUI-Skalierung.
- `v279_cp14_occulus_gui_navigation_and_tab_safety.py`: Modpack-sichere Oculus-Reihenfolge nach `tab.index()`, aber Seitenlayout anhand der **registrierten Ordinal-Reihenfolge** – je acht obere und acht untere Tabs, insgesamt 16 pro Seite, ohne Überlappung, ohne Array-Index-Absturz bei ausgelassenen Tab-IDs, ohne doppelte Widgets bei `init()`, Buttons begrenzt.
- `v280_cp14_spellbook_selection_gametests.py`: **sechs Forge GameTests** zu negativem/zu großem SelectedSlot, aktivem Zauberslot 0–7, Grenzen und Vor-/Zurückschalten.
- `v281_cp14_occulus_active_tab_highlight.py`: Ausgewählter Tab wird in der tatsächlich sichtbaren Seite und oberen/unteren Reihe richtig markiert.
- `v282_cp14_spellbook_occulus_source_gate.py`: Source-Gate auf CP14 HUD/SpellBook/Oculus und **20 definierte CP14 Forge-GameTests**, nicht ausgeführt.

**v2.83–v2.84 (in dieser Arbeitsphase):**
- `v283_cp14_occulus_live_point_panel_mouse_coords.py`: Oculus `mouseDragged` und `mouseScrolled` jetzt im gleichen GUI-lokalen Koordinatensystem wie Klick-/Loslassereignisse, damit Panning und Skillbaum-Zoom auch bei versetztem Fenster richtig funktionieren.
- **SkillPointPanel aktualisiert nicht mehr nur beim Öffnen**: Der angezeigte Skillpunktbestand wird einmal pro Player-Tick aus den bereits **client-synchronisierten** Daten gelesen. Nach dem Lernen einer Fähigkeit bleibt der Wert damit nicht bis zum nächsten Öffnen veraltet. Keine neuen Pakete, Serverberechtigungen oder Skillpunktquellen. Bei fehlendem Clientplayer bleibt das Panel leer statt auf einen `null`-Player zuzugreifen.
- `v284_cp14_occulus_live_ui_source_gate.py`: Striktes Source-Gate für die beiden Mauskoordinatenwege, die per Tick aktualisierte Anzeige und die bereits vorhandene Client-zu-Server-Trennung; schreibt `cp14_v284_live_occulus_source_evidence.json` und erhöht Gradle-Modversion auf `1.5.0-restored.284`.

### Bereinigte Doppelversionen

Bei der GitHub-Prüfung waren zwei **unterschiedliche** Serien mit Versionsnummern v278–v281 parallel in den Workflow geraten. Beide enthalten Änderungen an denselben SpellBook-/Oculus-Dateien und verlangen dieselben `gradle.properties`-Versionsanker. Das hätte die Patchanwendung abgebrochen.

**Behoben:** Die ursprüngliche vollständige **v278–v282**-Serie bleibt die einzige angewendete Strecke. Die alternative Oculus-/SpellBook-Serie mit ebenfalls v278–v281 bleibt als Code-Referenz im Repo, **wird aber nicht erneut ausgeführt**. Die zusätzliche, noch nicht vorhandene Funktionalität wurde als **v283/v284** hinter die vereinheitlichte v282-Sequenz gesetzt.

## Aktuelle Checkpoint-Kurzbilanz

| Checkpoints | Stand |
| --- | --- |
| **CP0–CP3** Originalklasse/Kern-Zauber/Rezeptrestauration | Teilweise im Tracker, Survival-Abnahme fehlt |
| **CP4–CP8** Etherium, sechs Maschinen, Flicker, Keystone, Binding/Foci | Umfangreiche Quellcode-Implementierung, Laufzeitprüfung ausstehend |
| **CP9–CP11** Guardian-Bosse, Kreaturen, Affinitäten | Umfangreiche Quellcode-Implementierung, Boss-/Survival-Prüfung ausstehend |
| **CP12–CP13** Fortbewegung/Utility und Weltgenerierung | Teilweise / weit fortgeschritten, Realserver-Abnahme fehlt |
| **CP14** GUIs, Original-HUDs, Animationen und Sounds | **Quellcode bis v2.84**, Build/Client-Test offen |
| **CP15** Multiplayer-, Stabilitäts-, JEI-/Migrations- und Release-JAR-Abnahme | Noch offen |

## Was CP14 noch zum Abschluss braucht

1. Tatsächlicher Java-17-ForgeGradle-Build und Dedicated-Server-Abnahme, einschließlich **20 erfolgreicher CP14-GameTests** plus Regressionen aller früheren CPs.
2. 1.20.1-Client: Oculus-Seiten/Klicks/Scrollen/Ziehen/Skillkauf und neue Skillpunkte bei verschiedener GUI-Scale visuell prüfen; SpellBook mit normalen, Backup- und manipulierten Selections, beiden Händen und Multiplayer testen.
3. Guardian Cast/Hurt/Death, Flicker/Broom/Air-Sled-Animationen, Audio und Shader/Client-Ressourcenpaketkonflikte tatsächlich ansehen.
4. Die ursprünglichen **110 OGG-Samples** sind als Nutzer-Ressourcenpaket verfügbar; vollständige Event-/Sound-Kontextparität ist damit noch nicht belegt.
5. CP13-Weltgenerierung und CP15 2-Spieler-Langzeit-Survival inklusive Save/Reload, JEI, Installation und **spielbarer Forge-JAR**.

**Evidenzstatus:** Source-Gates angelegt und in den Build-Workflow eingetragen, **keine Live-Ausführung in dieser Session**. CP14 **nicht DONE**.
