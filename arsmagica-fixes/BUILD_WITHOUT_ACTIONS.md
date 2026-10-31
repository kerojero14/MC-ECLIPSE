# Ars Magica: Forge-Build ohne GitHub Actions

Dieses Repository hat derzeit ein aufgebrauchtes GitHub-Actions-Kontingent. Der
Build muss deshalb **nicht** warten, bis GitHub die Runner erneut freigibt.

## CP15 – geprüfter finaler Build (aktueller Workflow)

`arsmagica-fixes/cp15_release_preflight.py` prüft **vor** dem Build
sämtliche im Workflow referenzierten Python-Skripte auf Syntax,
Vollständigkeit und richtige Ausführungsreihenfolge. Die aktuelle
Patchkette umfasst **345 eindeutige direkt angewendete Patches**
(Stand 31.10.2026); nur ein echter Forge-Build kann bestätigen,
dass alle Java-Klassen anschließend korrekt kompilieren.

Auch mit Java 21 lässt sich die reine Quellcode-Vorprüfung starten,
**ohne Forge/Maven oder Minecraft zu verwenden**:

```bash
python3 arsmagica-fixes/build_without_actions.py --check-only
```

Der finale Original-Asset- und GameTest-Build lautet **nach** Upload
der ursprünglichen 1.10.2-JAR in einen **privaten, nicht versionierten**
Codespace-Ordner und nach Installation/Aktivierung von JDK 17:

```bash
export AM2_ORIGINAL_JAR=/absolute/private/path/ArsMagica2-1.10.2-1.5.1-19.jar
python3 arsmagica-fixes/build_without_actions.py --reset-upstream --gametest --require-original-assets
```

`--require-original-assets` verweigert den Release-Check bei fehlender
oder falscher Original-JAR und kontrolliert **alle 110 Original-OGGs
bytegenau im tatsächlich kompilierten Mod-JAR**. Ohne diese Option
ist ein Kandidat als moderner Fallback möglich, aber nicht als
vollständige historische Audioausstattung freigegeben.

Der Build-Helfer entfernt vor jedem neuen Build alte `dist/`-Kandidaten,
verifiziert die eingebauten Haupt- und GameTest-Klassen und verwendet
dieselbe ForgeGradle-Abhängigkeitskonfiguration wie GitHub Actions.
`cp15_release_preflight_evidence.json` dokumentiert fehlgeschlagene
Checks. **Auch ein GameTestServer-Exitcode 0 ist noch keine
2-Spieler-, Client-, Survival- oder JEI-Abnahme.** Die Logdatei
`local-build-logs/forge-gametest-server.log` muss tatsächlich
durchgesehen werden; Fehler werden vor Freigabe der finalen JAR
korrigiert.

`arsmagica-fixes/build_without_actions.py` führt die **wirklichen** Shell-
Schritte aus `.github/workflows/arsmagica-legacy-integration.yml` in ihrer
Reihenfolge auf einem lokalen Rechner oder in GitHub Codespaces aus.

## Möglichkeit 1: GitHub Codespaces (empfohlen)

1. Repository `kerojero14/MC-ECLIPSE` auf GitHub öffnen.
2. Über **Code → Codespaces → Create codespace** einen Codespace erstellen.
   Ein Rechner mit **4 CPU-Kernen / 8 GB RAM** ist für den Forge-Gradle-Build
   praktischer als die kleinste Variante; nur auswählen, wenn das persönliche
   Codespaces-Kontingent dafür ausreicht.
3. Im Browser-Terminal den richtigen Entwicklungsbranch wählen:

   ```bash
   git fetch origin audit/arsmagica-v080-cp3-survival-acceptance
   git switch audit/arsmagica-v080-cp3-survival-acceptance
   ```

4. Java 17 sicherstellen (GitHub Codespaces verwendet teilweise Java 21):

   ```bash
   sudo apt-get update
   sudo apt-get install -y openjdk-17-jdk unzip
   export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
   export PATH="$JAVA_HOME/bin:$PATH"
   java -version
   python3 --version
   ```

5. **Bei der finalen Release-Abnahme** führt ein Befehl erst die komplette
   Forge-Integration, dann die Artefaktprüfung und anschließend **genau einen**
   echten Forge GameTestServer-Lauf aus:

   ```bash
   python3 arsmagica-fixes/build_without_actions.py --gametest
   ```

   Soll vorher nur ein technischer Build erfolgen, lässt man `--gametest`
   weg. Dann wird der GameTestServer **nicht** gestartet. Dies ist ausdrücklich
   keine Survival- oder Release-Abnahme.

   ```bash
   python3 arsmagica-fixes/build_without_actions.py
   ```

   Der lokale Runner überspringt den im CI-Workflow enthaltenen GameTest-
   Schritt kontrolliert und führt ihn, falls `--gametest` gesetzt ist, erst
   **nach Prüfung der gebauten JAR einmalig** aus.

6. Wenn der Forge-Build erfolgreich ist, findest du die JAR unter
   `dist/arsmagicalegacy-*.jar`. Im Codespaces-Dateiexplorer rechtsklicken
   und **Download** wählen.

7. Bei Fehlern: Die relevante Datei unter `local-build-logs/` herunterladen
   und im Ars-Magica-Chat teilen. Besonders `forge-gametest-server.log`
   enthält die Detailursachen der Ice-Guardian-/Altar-Tests.

**CP14 Original-GUIs, HUD und alle 110 historischen Sounds:**
Die vollständige Originalübernahme funktioniert beim finalen Build nur,
wenn `AM2_ORIGINAL_JAR` auf die lokal vorhandene, SHA-verifizierte
`ArsMagica2-1.10.2-1.5.1-19.jar` verweist. Beispiel:

```bash
export AM2_ORIGINAL_JAR=/absolute/path/ArsMagica2-1.10.2-1.5.1-19.jar
python3 arsmagica-fixes/build_without_actions.py --gametest
```

Die originale JAR gehört **nicht** in Git. Ohne diese Variable
werden funktionierende moderne Soundressourcen und GUI-Fallbacks
beibehalten, aber **nicht** alle 110 historischen OGGs in die
Mod-JAR eingebunden. Den tatsächlichen Importstatus dokumentiert
`cp14_v285_complete_original_sounds_evidence.json` beim Build.
CP14-Source-Freeze: `checkpoint-14-source-closure-v286.md`.

**Achtung:** Bestehende Source-/CI-GameTests bedeuten noch keine reale
Multiplayer-Survival-Abnahme. Nur eine ausgeführte Testumgebung kann
das bestätigen.

## Möglichkeit 2: Auf deinem PC oder Linux-Server

Das Repository in den genannten Entwicklungsbranch klonen, Java 17, Python
3.11+, Git und Bash installieren und denselben Python-Befehl ausführen.
Unter Windows eignen sich **WSL2 Ubuntu** oder **Git Bash**; für umfangreiche
Forge-Gradle-Builds ist WSL2 am zuverlässigsten.

## Häufige Fehler

- **Wrong Java version:** JAVA_HOME/PATH auf JDK 17 setzen; Java 21 reicht
  trotz neuerer Versionsnummer für dieses Forge-47-Projekt nicht zuverlässig.
- **Missing v0.36 ZIP:** Der Root-Commit/Checkout muss die ursprüngliche
  `ArsMagica_Restored_Forge_1.20.1_Source_v0.36.zip` enthalten.
- **Already generated checkout:** Patches sind nicht beliebig erneut ausführbar.
  Bei einem neuen Versuch `--reset-upstream --gametest` verwenden. Das löscht
  ausschließlich den erzeugten Ordner `arsmagica-upstream`; vorher eigene
  Änderungen daran sichern.
- **Gradle Maven download error:** Der Codespace braucht Internet; Dependencies
  werden erstmalig durch ForgeGradle bezogen.
- **GameTestServer returns nonzero:** JAR aus dem Build **noch nicht** als
  Survival-geprüft freigeben. Fehlerlog aus
  `local-build-logs/forge-gametest-server.log` untersuchen.
- **No remaining Codespaces quota:** Ein lokaler Rechner verbraucht weder
  GitHub-Actions- noch GitHub-Codespaces-Kontingent.

## Nachweise und Grenzen

Der Runner protokolliert alle historischen Source-Patches einzeln. Die
Implementierungen für CP3 v0.84 und CP4 v0.82–v0.86 werden **nicht**
übersprungen. Er wendet vorhandene Workflow-Reparaturen ebenfalls an,
kompiliert per Gradle und verifiziert die erzeugte Mod-JAR genau wie die
Integration in GitHub Actions.

Codespaces hat ein **separates** Nutzungsbudget von GitHub Actions; es ist
aber nicht unbegrenzt kostenlos. Nach jeder Session Codespace **Stop**
auswählen, um keine unnötigen Compute-Stunden zu verbrauchen.

**Status zum Erstellen:** Runner-Skript hinterlegt und statisch geprüft,
nicht eigenständig in einer Netz-/Forge-Laufzeit gebaut. Kein grüner
Forge-Build oder fertige CP3-/CP4-Freigabe behauptet.
