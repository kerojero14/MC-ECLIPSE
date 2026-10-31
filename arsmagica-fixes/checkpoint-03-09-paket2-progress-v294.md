# Päckchen 2 – CP3 + CP9 – Quellcodefortschritt v2.94

**31. Oktober 2026 · Minecraft 1.20.1 · Forge 47.4.10 · Java 17**

**Status: SOURCE-MILESTONE, NICHT TESTABGENOMMEN.** Wie vereinbart wird der vollständige Forge-/GameTest-/Survival-Durchlauf für CP15 reserviert. Diese Patches sind auf GitHub gespeichert, aber noch nicht gegen einen vollständig generierten Upstream und Forge kompiliert.

## CP3 – Crafting Altar, originale Rezeptsequenzen

Die bestehende v0.84-Matrix dokumentiert **116/116 historische Rezeptarrays**, davon 115 mit ursprünglich vorhandenen physisch zuordenbaren Reagenzien; das alte Nauseate-Original verlangte einen im Survival nicht als Item erhältlichen Endportal-Block. Das ist *Rezeptdatenabdeckung*, kein Nachweis vollständiger Spielbarkeit.

**Konkreter Build-Blocker repariert:** In `v084_cp3_final_original_arrays.py` folgte hinter der regulären Abschluss-`print`-Zeile versehentlich ein ca. 4.459 Zeichen langer, duplizierter Python-Codeabschnitt. Dieser enthielt eine einzelne `,registryText)`-Zeile und eingerückte Anweisungen außerhalb ihres Blocks. Der doppelte Anhang wurde aus dem ORIGINALEN Schritt entfernt; die beabsichtigte erste Rezeptimplementierung und ihre Versionierung bleiben erhalten.

**v2.91 `v291_cp3_recipe_integrity_gate.py`:** Vor dem finalen Forge-Build wird der reparierte v0.84-Patch per Python-AST auf Syntax geprüft. Der fertige, geschichtete Datenstand muss zudem die kritischen Originalfolgen für Daylight, Moonrise, Dismembering, Prosperity, Charm (leere Phylactery), Summon (volle Phylactery + 1500 DARK Etherium), Binding und Nausea enthalten. Ein Endportal-Item wird nicht frei craftbar gemacht. Das Gate meldet `cp3_v291_recipe_integrity_evidence.json`.

**Offen:** Echte Altar-Multiblock-Bedingungen, Itemwurf-Reihenfolge, vollständiges Crafting, Etherium-Nachlieferung, Server-Neustart und 2-Spieler-Survival. Die alten CP3-GameTests bleiben zur finalen Ausführung vorgemerkt.

## CP9 – Guardian-Bosse, seltene Beute und Water-Guardian-Speicherstand

Die zehn Guardian-Bosse, KI, neun seltenen Originalbeuten und ihre Auswirkungen sind in den früheren CP9-Patches vorhanden. **Wichtiger Cross-CP-Abgleich:** Die zehnte seltene Beute, der echte Air Sled mit 30-%-Drop nach Player-Kill, wurde bereits in **CP12 v2.16** ergänzt – nicht nochmals registrieren und nicht doppelt in den Loot-Tabellen eintragen! Der Soulbound-Schutz für neun Beuten stammt aus CP11 v2.06; der Air Sled kommt in CP12 hinzu.

**Neue konkrete Funktion v2.92:** `WaterGuardian` speichert jetzt die UUID des echten Masters für jeden Klon (`CP9CloneMaster`). Nach Save/Reload verbindet sich der Klon ausschließlich mit einem lebenden, bereits geladenen Water-Guardian-Master, ohne Chunks nachzuladen oder neue Entities zu erzeugen. Der Master nimmt höchstens zwei zugehörige Klone wieder auf. Ohne wiederfindbaren Master wird ein verwaister Klon nach 100 Ticks entfernt; alte 400-Tick-Lebensdauer bleibt erhalten. Dadurch kann auch nach einem Neustart ein Treffer auf den wiederverbundenen Klon die vorhandene Uber-Spin-Phase auslösen. Es wird kein Bosskampf neu balanciert.

**v2.93:** Drei neue Forge-GameTests definiert: gespeicherte Klon-Master-UUID, Wiederverknüpfung + Klontreffer/Uber Spin nach NBT-Reload und tatsächliche Air-Sled-Item-/Entityregistrierung.

**v2.94:** Quelle-Gate prüft die zehn seltenen Beuteeinträge, genau einen 30-%-Pool pro Guardian, originale Player-Kill-Ausnahmen, Soulbound-NBT, CP12-Sled-Registrierung sowie die neuen Water-Guardian-NBT-Hooks. Beweisdokument: `cp3_cp9_v294_paket2_source_evidence.json`.

## Integrationskette

`v290` (CP1+2) → `v291` (CP3 Originalrezepte) → `v292` (CP9 Water-Klon-Speichern) → `v293` (3 CP9 Forge-GameTests) → `v294` (gemeinsames Fail-Closed-Source-Gate) → ForgeGradle/CP15.

**Echte Testausführung:** null neue Forge-Tests in dieser Phase, Java-17-Forge-Kompilierung ebenfalls noch nicht durchgeführt; keine neue Release-JAR. Der neue `WaterGuardian`-Patch ist ohne Laufzeitbeweis nicht als vollständig verifiziert zu werten.

**Nächstes Päckchen gemäß Nutzer-Roadmap:** CP10 + CP12, danach CP13 und finale CP15-JAR.
