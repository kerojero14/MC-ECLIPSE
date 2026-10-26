# CP3 v0.81a – Originalrezept-Abgleich (nicht CP3-Abnahme)

Stand: 26.10.2026. Originalreferenz: `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

## Was konkret geändert wurde

- Im ursprünglichen `am2.spell.component.Accelerate.getRecipe()` stehen **gelbe Rune, Lederstiefel, Redstone**. In `Freeze.getRecipe()` stehen **blaue Rune, Schneeblock**. Diese beiden historischen Rezepte wurden bereits durch `v076_cp2_recipe_accuracy.py` richtig integriert, fehlten aber in der bisherigen individuell abgeglichenen CP3-Abdeckungszählung. Jetzt werden sie nochmals gegengeprüft und mit Herkunft `v076` gezählt.
- Das originalhistorische `am2.spell.modifier.BuffPower.getRecipe()` enthält **Glasflasche, Redstone, Glowstonestaub, Ghast-Träne, Spinnenauge, Netherwarze, Schwarzpulver, Smaragd**. Der 1.20.1-Upstream-Name des gleichen Modifikators ist `effect_power`; das neue Overlay `v081a_cp3_original_recipes.py` ersetzt **dessen** bestehende Rezeptsequenz und **registriert nicht einen zweiten Modifier**.
- Die drei Forge-GameTests in `EclipseCP3OriginalRecipesBatch5GameTests` prüfen beim Runtime-Laden alle **13 Ingredienzen in der nummerierten Originalreihenfolge**, inklusive Ablehnung von Bedrock und abweichenden benachbarten Zutaten.
- Die Overlay-Reihenfolge wurde in beiden Workflows vor dem `v080_cp3_coverage_evidence.py`-Lauf erweitert. Die bestehende Mod-ID bleibt `arsmagicalegacy`.

## Messung

| Indikator | Alter Stand | Stand nach Overlay (noch CI-offen) |
|---|---:|---:|
| Historische getRecipe()-Arrays mit mindestens einem Schritt | 116 | 116 |
| Unabhängig auf historischen Bytecode abgeglichene Rezeptfolgen | 62 | **65** |
| Abdeckung | 53,45 % | **56,03 %** |
| Noch nicht individuell abgeglichen | 54 | **51** |
| Neue historische Recipe-Arrays zusätzlich implementiert | – | **1** (`BuffPower` / `effect_power`) |
| Bereits implementierte, bisher nicht gezählte Arrays | – | **2** (`Accelerate`, `Freeze`) |
| Neue Forge-GameTests | – | **3, Lauf noch zu bestätigen** |

## Verbleibende Abnahme-Blocker

- Die neuen Forge-/Startup-Workflows müssen erfolgreich durchlaufen. **Ungetesteten Code nicht als spielbar ausgeben.**
- Zusätzlich zum bisherigen Stand bleiben **51** historische Rezeptsequenzen ohne Einzelabgleich, darunter besondere Zutaten und die mit CP4 verknüpften Geräte.
- Ice-Guardian-Beschwörung und sämtliche Altar-/Etherium-/Chunk-NBT-Tests müssen mit grünem Lauf belegt werden.
- Ein dedizierter Serverneustart, **laufende** Altarherstellung über diesen Neustart und der tatsächliche Zwei-Spieler-Survival-Prozess sind nicht durch reine Datensatz-Tests abgenommen.
- CP3 bleibt **PARTIAL**. CP4 beginnt erst nach der CP3-Abnahme.
