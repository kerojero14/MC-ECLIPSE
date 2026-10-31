# Ars Magica: Restored – CP3 Rezept-Abschluss / CP4 Energie v0.86

**Stand:** 26. Oktober 2026 · **Repository:** `kerojero14/MC-ECLIPSE` · **PR:** #48 · **Mod-ID:** `arsmagicalegacy` · **Ziel:** Minecraft 1.20.1, Forge 47.4.10, Java 17.

Originalvorlage: `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

## CP3 – was tatsächlich im Code fertig ist

Die historischen `getRecipe()`-Arrays aller **116** nichtleeren historischen Spell-Parts sind nun einzeln erfasst. Der letzte Batch `v084` ergänzt:

| Originalklasse | Modernes Rezept / historische Zutatenfolge |
|---|---|
| Charm | rote Rune → LIFE-Affinitätsessenz → **leere** Crystal Phylactery |
| Daylight | Sunstone → Uhr → Pure Essence Core |
| Moonrise | Moonstone → Uhr → Pure Essence Core |
| Nauseate | **Original: Endportal-Block.** Minecraft bietet dafür kein Survival-Item; ein absichtlich **unbeschaffbarer** Marker wahrt die Schranke |
| Summon | Chimerite → gereinigter Vinteum-Staub → Cerublossom → Monster Focus → **gefüllte** Crystal Phylactery → **1.500 DARK Etherium** |
| Dismembering | Base Essence Core → Wither-Skeleton-Schädel → Knochen |
| Prosperity | Goldbarren → Base Essence Core → Goldbarren |
| Binding | Chimerite → Holzschwert → Steinschaufel → Eisenhacke → Goldaxt → Diamantspitzhacke → Original-Binding-Catalyst-Wildcard |

**Präzise Messung:** 116/116 historische Recipe-Arrays im Port zugeordnet; **115/116 physische Zutatenidentitäten** ohne Sonderfall; Nauseate nutzt bewusst einen unerhältlichen 1.20.1-Sentinel anstelle des ebenfalls unerhältlichen Original-`Blocks.END_PORTAL`. Das sind **keine 100 % nachgewiesene Gameplay-Funktionalität**.

Die originalen Essence-Core-Item-IDs und Core-Bildressourcen sind angelegt, aber es gibt **keine erfundene Vanilla-Rezeptabkürzung**: Ihre echte historische Herstellung aus den Geräten der Folge-Checkpoints ist noch nicht verfügbar. Phylactery-Full/Empty-Crafting nutzt die vorhandene spezielle v0.36/v0.40-Altar-Ingredient-Logik. Die ursprünglichen sieben Binding Catalysts bilden gemeinsam die historische Wildcard.

Zusätzlich **8 neue Forge-GameTests** und ausführliche statische Rezeptstufen-/NBT-Checks in **beiden** GitHub-Workflows. Der bisherige Abdeckungs-Job wurde **hinter alle neu installierten Overlays verschoben**, damit er den tatsächlich vollständigen Stand prüft.

### CP3-Release-Gate weiterhin offen

- Die neue v0.84–v0.86-Overlaykette hat **keinen grün bestätigten Forge-Java-Compiler-/GameTest-Lauf**. Letzter voll durchlaufener GameTestServer war v0.81 mit 201 Tests; obligatorischer `testiceguardianspawnritual` fehlgeschlagen und `testarcaneguardianspawnritual` optional rot.
- Eine echte **laufende** teilweise bezahlte Altar-Transaktion wurde noch nicht über separate dedizierte Server-JVMs, Chunk-Ent-/Neuladen und zwei gleichzeitig verbundene Spieler abgenommen.
- Reale historische Core-Produktionsmechanik fehlt. Folglich ist **CP3 Rezept-Zuordnungs-Batch fertig, aber CP3 Survival-Release nicht DONE**. Keine als voll spielbar getestete neue JAR behaupten.

## CP4 – implementierte Energie-Infrastruktur

- `v082`: registrierte Mana Battery (250.000 Storage, 1.000 Transfer pro 20 Ticks, Redstone-Gate, ein Typ gleichzeitig), Essence Conduit mit 10-Block-Relais, `EclipsePowerNodeRegistry`, `EclipsePowerNodePathfinder`, echte Provider-/Consumer-Capabilities, Crystal-Wrench-Links, gespeicherte Positionen/Balancen, historisches Crafting und Originaltextur-Pixel.
- `v085`: **Black Aurem und Celestial Prism** markieren ihre BlockEntity bei jedem echten Etherium-Erzeugen/Verbrauchen als gespeichert geändert und invalidieren Fähigkeiten beim Entfernen/Chunk-Unload. Vier zusätzliche Forge-Tests prüfen Persistenz über BlockEntity-NBT und ungültige Capability-Handles.
- `v086`: **Obelisk** invalidiert Item- und Etherium-Handles beim Unload. `SimpleEtheriumProvider` verwendet sichere `long`-Arithmetik statt `int`-Überlauf; negative Aufladung ist nicht zulässig; volle Speicher können nicht durch Überlauf auf null springen. Obelisk-Fuel prüft Überlauf vor `canStore`. Zwei zusätzliche Forge-GameTests.
- v0.82 + v0.85 + v0.86 enthalten zusammen **10 neue CP4-Forge-GameTests**, plus Python-Regressionen und vorhandene CP3-Transaktions-GameTests.

## GitHub Actions – aktuell externer Abnahme-Blocker

Die jüngsten v0.86-Runs (beispielsweise `40399790428`, `40399790506`) beenden sich nach ca. 3–5 Sekunden als **failure**, ohne dass ein Runner seine Schritte ausführt. Der Dienst liefert dafür keine nutzbaren Joblogs; aus diesen Meldungen lässt sich **kein Java-Compilerergebnis** ableiten. Die CI-Concurrency wurde auf branchbasierte `cancel-in-progress: true` umgestellt, um redundante Push-/PR-Läufe nicht mehr aufzustauen; das hat den Runner-Blocker bisher nicht beseitigt. GitHub Actions Quota/Billing/Repository-Ausführungsberechtigungen sind als mögliche Ursachen **von GitHub aus zu prüfen**, nicht als erwiesene Diagnose zu behaupten.

## Abnahme für nächste Freigabe

1. GitHub Runner startet wieder; vollständiger Forge-Compile + registrierte Datapacks + alle obligatorischen GameTests grün.
2. Ice-Guardian-Pflichttest ohne Umgehung der Ring- oder Kälte-Anforderungen reparieren.
3. Original Essence-Core-Herstellungsweg implementieren, Survival von Oculus bis Spell Parchment durchspielen.
4. CP4: Generator → Wrench → Mana Battery → Conduit → Crafting Altar wirklich mit Redstone schalten und jede Etherium-Transaktion auf Ladungs-Erhaltung prüfen.
5. Speichern/Neustart/Chunk-Laden/2 Spieler tatsächlich mit einem laufenden Altar verifizieren.
6. Erst dann **CP3 DONE** und CP4 Release-Gate auf grün setzen.

**Checkpoint-Status:** CP3 **PARTIAL (Original-Rezeptzuordnung abgeschlossen)**; CP4 **PARTIAL (Power-System-Code implementiert, Runtime-Abnahme offen)**.
