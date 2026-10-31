# CP15 – erster echter Release-Build-Versuch und Sicherheitsprüfung

**Datum:** 31. Oktober 2026  
**Projekt:** Ars Magica 2 originalgetreu wiederherstellen, Minecraft 1.20.1 / Forge 47.4.10 / Java 17  
**Branch:** `audit/arsmagica-v080-cp3-survival-acceptance`  
**Letzter Source-Patch:** `1.5.0-restored.302` – **dies ist keine spielbare oder kompilierte Release-Version.**

## 1. Was tatsächlich in dieser Session geprüft wurde

| Prüfschritt | Tatsächliches Ergebnis |
|---|---|
| JDK dieser Chat-Container-Umgebung | **Java 21.0.12**, nicht benötigtes Java 17 |
| GitHub-Clone `git ls-remote` | **FAILED**: `Could not resolve host: github.com` |
| Maven-Dependency-Erreichbarkeit | **FAILED**: `Could not resolve host: repo.maven.apache.org` |
| Ursprüngliche `ArsMagica2-1.10.2-1.5.1-19.jar` (28,5 MB) | **PASS** SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006` |
| Original-Soundinventar | **PASS** 89 Sounds-JSON-Events / **110 OGGs** mit `OggS`-Signatur, ZIP-CRC fehlerfrei |
| GitHub-Workflow referenzierte Python-Dateien | **477 eindeutige Quellen, 0 fehlende Pfade** |
| Direkt angewendete Patchkommandos | **345, 0 doppelt**; Source-Reihenfolge auf GitHub nachvollzogen |
| Lokaler ForgeGradle-Build v3.02 | **NICHT AUSGEFÜHRT**, da Java17 + GitHub/Maven-DNS fehlen |
| Aktuelle 1.20.1 Forge-GameTests | **NICHT AUSGEFÜHRT** |
| Tatsächlich gebaute `arsmagicalegacy.jar` | **KEINE** |
| Multiplayer/Survival-Release-Abnahme | **NICHT AUSGEFÜHRT** |

Dies sind konkrete Umgebungs- und Repo-Metadatenprüfungen; kein Build oder Test wird als bestanden ausgegeben, solange kein echter Lauf vorliegt.

## 2. Echte CP15-Quellcodeänderungen

- `arsmagica-fixes/cp15_release_preflight.py` neu: liest selbstständig den tatsächlichen CI-Workflow, prüft alle Python-Dateien durch `ast.parse`, markiert fehlende Pfade, doppelte v-Patchanwendung, verkehrte Patchreihenfolge, altes fehlerhaftes v0.84-Anhängsel und die SHA-256-Originalbasis. Es erzeugt `cp15_release_preflight_evidence.json`, auch bei Fehlschlag.
- Der gleiche Gate prüft eine **tatsächlich kompilierte JAR**: Forge-Mods-TOML, Sound-Registry, wichtige reale Hauptklassen und registrierte Forge-GameTest-Klassen sowie den SHA-256-Digest.
- Mit `--require-original-assets` kontrolliert der Gate, dass das lokale, SHA-verifizierte Originalarchiv vorliegt und die **110 historischen Originalsounddateien bytegenau** unter `assets/arsmagicalegacy/sounds/cp14/original/` in der finalen JAR enthalten sind. Es kann den Build nicht durch einen alten Ressourcenpaket-ZIP ersetzen.
- `arsmagica-fixes/build_without_actions.py` aktualisiert: Gate **vor** Netzwerk/ForgeGradle, `--check-only` auch ohne Java17, identische GitHub-Actions-ForgeGradle-Abhängigkeitsprofile (`GITHUB_ACTIONS=true`), automatisch leeres `dist/` vor jedem Build, strikter JAR-Gate nach Gradle, und kein pauschal falsches "alle GameTests/Survival bestanden".
- Vollständiger Workflow `.github/workflows/arsmagica-legacy-integration.yml` führt Source-Preflight vor Gradle aus, prüft die candidate JAR nach Build, und archiviert den CP15-Evidenzbericht.
- `BUILD_WITHOUT_ACTIONS.md` und `CP_STATUS_TRACKER.md` angepasst.

## 3. Exakter Weg zum realen CP15-Build

Diese Schritte müssen auf einem ausführungsfähigen **Linux-Java17-Rechner mit Internet** (z. B. im vorhandenen GitHub Codespaces-Projekt des Nutzers) laufen, nicht im offline Chat-Container:

```bash
git fetch origin audit/arsmagica-v080-cp3-survival-acceptance
git switch audit/arsmagica-v080-cp3-survival-acceptance

sudo apt-get update
sudo apt-get install -y openjdk-17-jdk unzip
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export PATH="$JAVA_HOME/bin:$PATH"
java -version

# ZUERST original 1.10.2 JAR privat in Codespaces hochladen.
# Weder in Git committen noch durch eine erfundene Datei ersetzen.
export AM2_ORIGINAL_JAR=/absolute/private/path/ArsMagica2-1.10.2-1.5.1-19.jar

# Ohne Compile- oder Maven-Download auditieren:
python3 arsmagica-fixes/build_without_actions.py --check-only --require-original-assets

# Danach kompletter frischer Gradle-Build + reale GameTestServer-Ausführung:
python3 arsmagica-fixes/build_without_actions.py \
  --reset-upstream --gametest --require-original-assets
```

Der Artefaktkandidat liegt nur nach echtem erfolgreichen Build unter `dist/arsmagicalegacy-*.jar`; logs unter `local-build-logs/`. Ein GameTestServer-Exitcode 0 ist ein erster Laufnachweis; der Log-Inhalt mit **wirklich gefundenen und ausgeführten** Tests muss zusätzlich auf vollständiges Pass/Fails geprüft werden.

## 4. Verbindliche Release-Abnahme (noch offen)

- [ ] Alle source- und original-asset-Gates auf dem echten Checkout bestanden
- [ ] Gesamte v0.36→v3.02-Patchkette ohne Fehler angewendet
- [ ] ForgeGradle Java 17 kompiliert und reobfuskiert vollständig
- [ ] JAR enthält die realen Klassen/registrierten GameTests und, für Originalrelease, **110/110** alte OGGs
- [ ] Alle gefundenen Forge GameTests in Logs real **ausgeführt und bestanden** – nicht nur in Java definiert
- [ ] Dedicated Server startet ohne Classloading-, Mapping-, Registry-, Mixin- oder Datapackfehler
- [ ] Echter Minecraft-Client testet Oculus, Inscription Table, Spellbook, Altar, Sound, GUI, Animation
- [ ] CP1–CP14 Survival-/Erz-/Witchwood-/Meteor-/Guardian-/Rift-/Spell/Transport-Verhalten und Save/Reload geprüft
- [ ] 2 Spieler/Server mit echten Gegenständen, mehreren GUI-Skalierungen, Inventar-/NBT-Persistenz, Client/Server-Sync, Weltupgrade und Modpack-Konflikten
- [ ] JEI/Curios/andere reale Modpack-Integrationen und finale JAR in einer frischen 1.20.1 Forge-47.4.10-Instanz erfolgreich

**Status:** CP15 begonnen, aber **keine Release-JAR freigegeben**, solange die tatsächliche Kompilierung und Tests nicht stattfinden. Fehlschläge sollen auf Basis des echten `local-build-logs/` behoben werden, statt erfundene Build- oder GameTest-Erfolge zu behaupten.
