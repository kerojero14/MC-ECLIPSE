# CP6 v1.27 – Flicker-Entity, Jar, Lure, Habitat-Integration

**Datum:** 27.10.2026 · MC 1.20.1 · Forge 47.4.10 · Java 17 · Mod-ID `arsmagicalegacy` · Zielversion `1.5.0-restored.127`

## Source-Implementierung

Die aktive, konfliktfreie Skriptreihe läuft nach v1.14 über
`v115_cp6_real_flickers_and_jars.py` bis `v127_cp6_lure_energy_gametests.py`.
Die zweite ältere alternative v1.13–v1.19-Reihe wird nicht auf denselben Quellcode angewendet: doppelte Jar-/Entity-/Menu-Registrierungen würden den Build blockieren.

- **Flicker-Entity:** In `AMEntities` tatsächlich registrierte Ambient-Entity, SynchedData-Typ und gespeicherte Affinität, Bewegung, rechtsklickbares Fangverhalten mit echtem Jar und sichtbarer Renderer.
- **Affinitäten:** Zehn historische Typen. Originalgewichte Air, Earth, Fire, Water je 50; Arcane, Ice, Lightning, Nature je 25; Life/Ender je 5.
- **Flicker Jar:** `AMItems.ECLIPSE_FLICKER_JAR`, leeres/gefangenes Jar, NBT-Affinität, originales geformtes Rezept `NWN / G G /  G ` (Goldnugget, Magic Wall, Glas-Pane). Original-Jar-Frame0-Sprites mit getrenntem leeren/gefüllten Modell und Farbe.
- **Flicker Lure:** Registrierte BlockEntity tickt tatsächlich. Nur bei Redstone und 5%-Zufallswurf entsteht ein Flicker (bei verfügbarem lokalem Speicher), 200-Tick-Einfangen im Fünf-Block-Umkreis, vier geladene benachbarte Forge-IItemHandler, Simulations- und Commit-Prüfung sowie tatsächliche Jar-Konvertierung.
- **Originaler Lure-Powerspeicher (v1.26):** Durch `javap -c -p` direkt aus der 1.10.2-JAR verifiziert: `TileEntityAMPower(200)`, `getChargeRate()=5`, `getRequestInterval()=20`. Die 1.20.1-Lure besitzt jetzt einen NBT-persistenten Etheriumpuffer mit Kapazität 200, lädt maximal 5 pro 20 Ticks über `EtheriumNetwork.take` und verbraucht 20 gespeicherte Etherium bei erfolgreichem Spawn. Kein Gratis-Spawning.
- **Habitat:** Echter ein-Slot Focus oder gefüllter Jar, benachbarte Lightning-Jar-Affinitäts-Upgrades und 13 historische Operator-Intervalle. Das GUI besitzt den ursprünglichen Atlas, einen Slot bei x79/y47 und das vollständige Spielerinventar. Serverauthentisierte Containeraktionen. Für Fishing wird der spezifische originale Redstone-Fall berücksichtigt.
- **Sicherung:** NBT-Speicher kann ItemHandler nicht auf Null oder mehr als einen Slot verändern; ungültige Indizes werden abgewiesen; nach Focus-Entnahme bleibt kein von der Maschine gesetzter Light-Block zurück.

## Testdefinitionen & ehrlicher Release-Status

**34 CP6 Forge-GameTests sind als Java-Quellcode definiert:** Operatoren, Licht, NBT/Inventar, Lure/Jar-Fang, Upgrades, GUI und Lure-Energiespeicherung.

**Keine dieser 34 neuen CP6-GameTests wurde nachweislich ausgeführt.** Ein erfolgreicher aktueller Java17-/Forge-47.4.10-Compile, Survival-Spielstart, Serverneustart sowie ein Zwei-Spieler-Multiplayer-Test sind ebenfalls **nicht bestätigt**. Es wurde ausdrücklich **keine JAR** gebaut. Die statischen Source-Gates sind lediglich programmiert und in die beiden nur manuell auslösbaren GitHub-Workflows integriert.

## Verbleibende Originaltreue / CP6 = PARTIAL

- EntityFlicker-Motion und Animationen historisch exakt, voll animierte Jar-Sprites statt Original-Frame0.
- Die übrigen affinity-spezifischen Operator-Masken, Marker-Routen, Filter-/Upgrade-Spezialeffekte, Lure-Power-Typ-Priorität.
- 13 Operatoren jeweils in echten Survival-Szenarien und mit geladenen/ungeladenen Chunkgrenzen verifizieren.
- Java17-/Forge-Compile sowie GameTestServer und Multiplayer-Abnahme; Fehler dann gezielt in Quellen beheben.

**CP6 bleibt bis zur tatsächlich erfolgreich geprüften Release-Abnahme PARTIAL, nicht DONE.**
