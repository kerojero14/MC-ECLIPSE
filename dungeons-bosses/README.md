# ECLIPSE Dungeons & Bosse – Standalone Forge 1.20.1

Die Mod-ID dieser Komponente ist jetzt **`eclipse_dungeons`**, getrennt von **`eclipse`** (ECLIPSE Core / Erze / Cases).

## GitHub-Build

- Minecraft 1.20.1, Forge 47.4.24, Java 17, Gradle 8.8.
- Workflow: `.github/workflows/eclipse-dungeons-bosses.yml`.
- Quelle: ursprüngliche v0.7 ZIP unter `dungeons-bosses/upload/`, die bei jedem GitHub-Build temporär entpackt wird.
- Die Schritte `patch_compiler_v07.py` und `rename_namespace.py` korrigieren die Forge-Compilerfehler und migrieren sämtliche NBT-Blöcke, Loot-IDs, Jigsaw-Pools, Soundnamen, Texturen, Sprachschlüssel, Java-Registrierungen sowie `mods.toml`.
- Veröffentlichte Mod-ID: `eclipse_dungeons`, Version `0.7.1-alpha`.
- GitHub Actions → neuester erfolgreicher Run → Artifacts → `ECLIPSE-Dungeons-Bosse-1.20.1-v0.7.1-eclipse_dungeons`.
- Die erzeugte JAR ist ein eigenes Forge-Mod und kollidiert in der Mod-ID nicht mehr mit `eclipse`.

**Hinweis zu bestehenden Welten:** Die alten Block-, Entity- und Struktur-IDs `eclipse:...` werden nicht automatisch nach `eclipse_dungeons:...` migriert. Vor dem Austausch der alten Dungeon-Mod bestehende Welten sichern. Die anderen ECLIPSE-Komponenten wurden nicht geändert.

Die Python-Hilfswerkzeuge prüfen Ressourcenreferenzen. Ein erfolgreicher Build bestätigt die Kompilierung, nicht einen vollständigen Spiel- oder Multiplayer-Test.
