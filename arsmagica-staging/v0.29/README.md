# Flicker-Habitat v0.29 – Integrationszwischenstand

Dieser Ordner enthält **noch keinen vollständigen Minecraft-Mod-Patch**. Die Datei `FlickerHabitatSettings.java` ist ein bewusst unabhängiger Java-17-Zustandskern für eine spätere interaktive Flicker-Habitat-GUI. Sie besitzt fünf aktuelle Betriebsarten, Aktivierung, einstellbaren Radius von 1–6 und eine Revision für konkurrierende GUI-Änderungen.

## Bereits hinzugefügt
- Fünf stabile Operator-IDs: item_transport, light, interdiction, gentle_rains, natures_bounty.
- Snapshot + atomare Update-Verarbeitung mit Versionsvergleich.
- Validierung ungültiger IDs und Radien; Laden des gespeicherten Zustands.
- Java-17-Testquelle ohne externe Bibliotheken.

## Noch erforderlich (nicht als fertig darstellen)
1. v0.28-Overlay verfügbar machen und Zustandskern in die bestehende Habitat-BlockEntity integrieren.
2. Forge-Netzwerkpaket für Client→Server-Einstellungen mit Rechte-, Distanz-, Chunk- und Dimensionprüfung.
3. Originaltextur als interaktive Screen verwenden, Auswahl-Buttons und Statusdaten an Server-Snapshots binden.
4. Alte fünf Operatoren auf den neuen Zustand umstellen und acht übrige Originalarten einzeln portieren.
5. Original-JAR- und Regressionstests, später ForgeGradle und Minecraft-Tests (Schritt 3).

**Hinweis:** Die lokale Quellcode-/ZIP-Umgebung war beim Erstellen dieses Zwischenstands nicht erreichbar. Deshalb wurde kein v0.29-Archiv erzeugt und der Test nicht lokal ausgeführt.
