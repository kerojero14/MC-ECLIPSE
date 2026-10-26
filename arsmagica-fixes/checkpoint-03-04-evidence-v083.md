# Ars Magica Legacy – CP3/CP4 Übergabe v0.83 (26. Oktober 2026)

Repository `kerojero14/MC-ECLIPSE`, PR #48, Branch `audit/arsmagica-v080-cp3-survival-acceptance`, Mod-ID `arsmagicalegacy`. Plattform: Minecraft 1.20.1, Forge 47.4.10, Java 17. Originalquelle: `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

## CP3 – historischer Spell-Part-Rezeptabgleich

**108 von 116 historischen nichtleeren `getRecipe()`-Folgen einzeln originalgetreu aus dem Bytecode übernommen (93,10 %).** Dies ist Rezept-Quellcodeabdeckung, **nicht** Survival-, Spielmechanik- oder Mod-Gesamtfertigstellung.

v0.83 ergänzt die folgenden 7 Folgen: `falling_star`, `mana_blast`, `mana_link`, `mana_shield`, `beam`, `self`, `toggle`. Sie benutzen die neuen echten Forge-Gegenstände `mana_battery`, `essence_conduit`, `lesser_focus`, `standard_focus`, `greater_focus` und `mana_focus` statt leerer Rezeptplatzhalter oder nicht auflösbarer Inventar-Item-Tags. Die historischen Foci wurden als fünf **registrierte Item-IDs**, fünf Shaped-Crafting-Rezepte und mit fünf aus dem 1.10.2-JAR verlustfrei übernommenen **16×16-Originalgrafiken** integriert. Die statischen Checks und sieben Forge-GameTests sind in beiden CI-Workflows eingetragen.

**Noch 8 Einzelabgleiche offen:** `Charm` (Crystal Phylactery), `Daylight` und `Moonrise` (Pure Essence Core), `Nauseate` (historisch `Blocks.END_PORTAL`, als Survival-Rezeptzutat nicht erhältlich), `Summon` (Mob Focus, gefüllte Crystal Phylactery, DARK Etherium), `Dismembering` und `Prosperity` (Base Essence Core), `Binding` (Binding Catalyst). Diese Mechaniken benötigen originale funktionierende Core-/Binding-/Phylactery-Geräte, teilweise eigene NBT-Zustände. Sie dürfen nicht mit billigen Ersatzitems, Fake-Cores oder unehrlicher 100%-Meldung übergangen werden.

### Historischer Teststand

- Zuletzt tatsächlich voll ausgeführte GameTest-Runde am v0.81d-Stand: **201 Tests**, **ein verpflichtender Fehler** `testiceguardianspawnritual`, zusätzlich **ein optionaler Fehler** `testarcaneguardianspawnritual`. Die neuen 39 historischen Rezepttests schlugen nicht fehl. **Der Lauf ist insgesamt rot.**
- Die echten Zwei-Spieler-Survival-Tests und eine während einer laufenden Altar-/Etherium-Transaktion gespeicherte, in einer zweiten JVM fortgesetzte Welt wurden noch **nicht** abgenommen.
- Bereits vorhandene `v081e_ice_ritual_diagnostics.py` schreibt gezielte Diagnosen ohne Spawn-/Biome-/Ritual-Bypass, aber ein erfolgreicher Diagnose-GameTest ist ausstehend.
- Die neueren CI-Workflows nach v0.82/v0.83 scheitern derzeit nach wenigen Sekunden **bevor ein GitHub Runner einen Schritt startet** (keine Steps, keine Logs; Runner-Name leer). Dieser Infrastruktur-Blocker ist weder ein grüner Build noch beweist er einen Compilerfehler im neuen Patch. Das muss mit regulärem Runner/Log wiederholt werden.

**CP3 bleibt PARTIAL – derzeit 108/116 Rezeptparität und die obigen Abnahme-Blocker. Nicht als DONE markieren.**

## CP4 – neuer PowerNode-Patch v0.82

**Implementiert im Overlay, aber noch nicht im Forge-Lauf bestätigt:**
- `EclipseManaBatteryBlock[Entity]`: echte registrierte Forge-Block-/Item-/BE-Typen, 250.000 maximale Etherium-Kapazität, höchstens 1.000 Einheiten je 20-Tick-Anfrage bei Redstone, Schutz vor negativen und überfüllenden Übertragungen, aktiver einzelner Etherium-Typ, Ausgabe als `IEtheriumProvider`, Aufnahme als `IEtheriumConsumer`, NBT für Ladung und Verknüpfungen.
- `EclipseEssenceConduitBlock[Entity]`: eigenständiges ursprüngliches Relais ohne Eigenerzeugung, bei Redstone deaktiviert.
- `EclipsePowerNodePathfinder`: nur bereits geladene Chunks, höchstens 10 Blöcke je direkter Reichweite/Relais-Hüpfer, begrenzte Suche und Conduit-Zwischenschritte.
- `EclipsePowerNodeRegistry`: fordert wirkliche Generator-Ladung an und erhält die Bilanz; Crystal Wrench verknüpft Provider mit Battery und Battery mit Altar.
- Crafting-Grids **direkt original aus `am2.defs.AMRecipes`-Bytecode** korrigiert: Mana Battery `IVI/VAV/IVI` mit Chimerite (I), Vinteum-Staub (V), Arcane Ash (A); Essence Conduit ` C /  S / SSS` mit Chimerite (C), Stein (S), in Minecraft 1.20.1 als gleichbreite Zeilen `" C "/" S "/"SSS"` kodiert.
- Item- und Blockmodels, Originaltextur-Pixel, Survival-Rezepte und Loot-Tabellen hinzugefügt.
- Vier Forge GameTests sowie Python-Regressionstests eingeplant, **noch nicht auf einem erreichbaren CI-Runner abgeschlossen**.

**CP4 bleibt IN PROGRESS.** Es fehlen das vollständige historische PowerNodeRegistry-Verhalten, sämtliche Sondernetzknoten/Generatoren, genaue Transferprioritäten, Relay-/Chunk-/Multiplayer-Abnahme und optische TESR-Originalrekonstruktion (CP14).

## Sperren bis zur Freigabe

1. GitHub Actions wieder lauffähig (Runner-Zuteilung, tatsächliche Logs statt leere Jobs).
2. Forge-Build, Datapack-/Registry-Load und GameTestServer inklusive Pflicht-Ice-Guardian grün.
3. Im Survival: Power-Generator → Crystal Wrench → Battery → Essence Conduit → Crafting Altar mit positivem/negativem Redstone und Vor-/Nachladen sowie korrekten Etherium-Salden.
4. Nach Chunk-Ent-/Beladen sowie echten separaten Server-JVM-Neustarts die gleichen Etherium-Salden/Links nachweisen und Reconnect mit zwei Spielern testen.
5. Alle acht CP3-Spezialrezepte mit echten historischen Komponenten und originalen Einschränkungen fertigmachen, einschließlich uncraftbarem Endportal-Fall ausdrücklich lösen.

**Keine v0.83-Release-JAR versprechen oder als vollständig spielbar ausgeben.**
