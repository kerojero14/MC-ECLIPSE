# ECLIPSE – Dungeons & Bosse (Forge 1.20.1)

Dieser Branch ist **nur** für das eigenständige Dungeon-/Boss-Buildprojekt (v0.7 Alpha). Die funktionierende Erze-/Cases-Mod auf `build/forge-1.20.1-ores-cases` wird nicht verändert.

## Einmalige Quellcode-Übergabe

1. Lade `ECLIPSE_Forge_1.20.1_v0.7_BUILD_READY.zip` aus dem Chat herunter (ca. 5,9 MB).
2. Öffne in GitHub **diesen Branch** und das Verzeichnis `dungeons-bosses/upload/`.
3. Wähle **Add file → Upload files**, lade die **unentpackte ZIP** hoch und committe auf diesem Branch.
4. GitHub Actions baut anschließend `gradle --no-daemon clean build` mit **Temurin Java 17** und **Gradle 8.8**.
5. Falls der Build erfolgreich ist: Actions → **Build ECLIPSE Dungeons & Bosse (Forge 1.20.1)** → jüngster Run → **Artifacts** → `ECLIPSE-Dungeons-Bosse-1.20.1-v0.7`.

Es wird *keine* JAR erstellt, solange die echte Quellcode-ZIP fehlt. Ein fehlgeschlagener Build muss anhand der GitHub-Actions-Logs behoben werden.

## Technische Angaben

- Minecraft 1.20.1; Forge 47.4.24
- Gradle 8.8; Java 17
- ECLIPSE-Mod-ID: `eclipse`
- Projektquelle: `dungeons-bosses/upload/*.zip` oder entpackt `dungeons-bosses/source/`
- Workflow: `.github/workflows/eclipse-dungeons-bosses.yml`

**Achtung:** Die separate Erz-/Cases-JAR und diese Dungeon-JAR haben dieselbe Mod-ID. Installiere beide nicht parallel. Die Quellen müssen vor einer gemeinsamen Veröffentlichung in den ECLIPSE-Core integriert werden.

Dies ist ein Build-Branch, keine Zusammenführung in `main`.