# CP3 v0.81 – Historische Rezept-Restauration und Survival-Release-Gate

Stand: 26.10.2026. Original-JAR: `ArsMagica2-1.10.2-1.5.1-19.jar` mit SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. Plattform: Minecraft 1.20.1, Forge 47.4.10, Java 17, Mod-ID `arsmagicalegacy`.

## Nachweisbarer v0.81-Zuwachs

- Die ursprünglich **62/116** einzeln aus historischem `getRecipe()`-Bytecode abgeglichenen Folgen sind durch v0.81 auf **101/116 (87,07 %)** angehoben. Das sind 39 zusätzliche Zählpositionen, darunter zwei bereits in v0.76 restaurierte, bisher nicht angerechnete.
- `v081a`: BuffPower → `effect_power` und erneute Abnahme von Accelerate/Freeze. Drei neue Forge-GameTests.
- `v081b`: 22 weitere Originalfolgen, einschließlich Mark/Recall, Blizzard, ManaDrain, Fury und Modifier; 22 echte registrierte Forge-GameTests mit exakter Zutatenfolge und Affinitätsessenz-NBT.
- `v081c`: sieben weitere, originale Potion- und Farb-Rezepte; sieben Forge-GameTests prüfen die historischen PotionTypes per Potion-NBT und erlaubte alte Farbstoffvarianten.
- `v081d`: sieben originale Form-/Contingency-Rituale inklusive **1000/25000/5000 Etherium** und historischer LIGHT/NEUTRAL/DARK-Spezifikationen; sieben Forge-GameTests prüfen Stufenzahl, Item-IDs und Energiegruppen.
- `v081e`: diagnostiziert den weiterhin fehlgeschlagenen Pflicht-Test `testiceguardianspawnritual` ohne seinen Ritualmechanismus zu umgehen.
- Jedes Overlay wird in beiden Workflows angewendet; `v080_cp3_coverage_evidence.py` und sein Test prüfen die tatsächlich installierten 101 nichtleeren Rezept-JSONs und verweigern unehrliche 100-%-Meldungen.

### Compiler/Runtime-Nachweise

- [Forge-Build am v0.81d-Stand erfolgreich](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/40388303335); gleiche Commitbasis `907b725b353182f23b6095a73a6bd39073918d3c`.
- [Lauf mit 201 GameTests](https://github.com/kerojero14/MC-ECLIPSE/actions/runs/40388303425): **ein erforderlicher Test** `testiceguardianspawnritual` weiterhin fehlgeschlagen; **ein optionaler** `testarcaneguardianspawnritual` fehlgeschlagen. Der Lauf ist insgesamt **rot**. Neue 39 Rezepttests wurden nicht als Fehler ausgegeben. Eine fehlerfreie GameTest-Abnahme wurde **nicht** erreicht.
- Die fünf Etherium-/Altar-NBT-Tests aus v0.80 wurden in diesem Lauf ebenfalls ausgeführt und nicht als fehlerhaft gemeldet. Sie ersetzen weder einen tatsächlichen Minecraft-Server-JVM-Neustart bei *laufendem* Ritual noch eine Zwei-Client-Abnahme.
- Der bestehende separate Startup-Workflow kann bei grünem GameTest einen Serverneustart mit vorhandener `level.dat` prüfen, **nicht** die Persistenz einer aktiven Crafting-Altar-Transaktion. Der neue Lauf hat diese Phase wegen des roten GameTests noch nicht erreicht.
- GitHub Actions Artifact-Speicherquote verhindert derzeit zuverlässig die Verteilung einer neuen Kandidaten-JAR. **Keine verifizierte neue Download-JAR behaupten.**

## Die noch 15 fehlenden Originalrezeptfolgen

| Historische Klasse | Wirklicher historischer Blocker | Zugehörige Arbeit |
|---|---|---|
| `Charm` | Crystal Phylactery | Special Items, Binding (CP8) |
| `Daylight` | ItemCore-Spezialmaterial | echte ItemCore-Familie |
| `FallingStar` | Mana Battery | CP4 Power-Netz |
| `ManaBlast` | Mana Focus / Greater Focus | CP4 und Foci |
| `ManaLink` | Mana Battery, Essence Conduit, Mana Focus | CP4 Power-Netz |
| `ManaShield` | Mana Focus | CP4 Power-Netz |
| `Moonrise` | ItemCore-Spezialmaterial | echte ItemCore-Familie |
| `Nauseate` | `minecraft:end_portal`-Block **nicht als Survival-Item erhältlich** | historisch unbeziehbaren Rezeptschritt ohne erfundenen Ersatz behandeln |
| `Summon` | Mob Focus, Crystal Phylactery, Dark Etherium | CP8/CP10 |
| `Dismembering` | ItemCore-Spezialmaterial | echte ItemCore-Familie |
| `Prosperity` | ItemCore-Spezialmaterial | echte ItemCore-Familie |
| `Beam` | Standard Focus und Power | CP4/Foci |
| `Binding` | Binding Catalyst, Bound-Item-Geräte | CP8 |
| `Self` | Lesser Focus und Power | CP4/Foci |
| `Toggle` | Greater Focus | CP4/Foci |

Diese 15 sind **nicht** als erledigt oder Survival-craftbar anzurechnen. Für Originalmaterialien existieren teilweise gesperrte Tag-Gates aus v0.75e. Die technischen Restpunkte dürfen nicht durch beliebige Ersatzgegenstände übersprungen werden.

## Verbindliches CP3-Abnahmeprotokoll

1. Für die verbleibenden 15 echten historischen Rezepte die Spezialitems, Generatoren, Foci und Zutatenreihenfolge mitsamt Registrierung, Rezeptressource, Tests und Überlebensbeschaffung herstellen.
2. ForgeBuild und *alle verpflichtenden* GameTests grün, einschließlich echter Ice-Guardian-Ritualbedingung, ohne Fixture-Cheat.
3. Im frischen Survival-Spiel tatsächlich Oculus → Inscription Table → Lectern → mehrstufigen Crafting Altar → Rune → alle Reagenzien → begrenztes Etherium → Spell Parchment → fertigen und wirkenden Zauber durchführen.
4. Während einer aktiven **teilweise bezahlten** Herstellung eine echte Welt speichern, vollständigen dedizierten JVM-Server neu starten, Chunk ent- und neu laden, Restladung exakt abbuchen, erfolgreich fertigstellen; keine Duplikation/Verlust.
5. Zwei getrennte Minecraft-Clients, gleichzeitige Altar-Interaktion, disconnect/reconnect, Absturz-/Doppelabbuchungsfreiheit manuell abnehmen.
6. Erst danach **CP3 DONE** setzen und CP4 als nächstes eigenes Checkpoint-System freigeben.

**STATUS: CP3 PARTIAL**. Rezepte source-level 101/116 (87,07 %); 15 Spezialfälle offen; GameTests nicht insgesamt grün; echte Survival/Multiplayer-Abnahme fehlt. Der Gesamtimplementierungsgrad der gesamten Ars-Magica-Restaurierung bleibt aufgrund zahlreicher weiterer unvollständiger CPs nur grob auf ~50–55 % schätzbar.
