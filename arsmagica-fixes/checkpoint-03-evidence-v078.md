# CP3 v0.78 second historical altar-recipe batch

Original source: user-provided ArsMagica2-1.10.2-1.5.1-19.jar,
SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.
We inspected each `getRecipe()` using actual `javap -c -p` on the original mod JAR.

| Historical component | Strict original ordered ingredients |
| --- | --- |
| Knockback | Yellow rune, piston |
| RandomTeleport | **Black** rune, ender pearl (was purple) |
| Levitation | **White** rune, Tarma Root (not Chorus Fruit) |
| LifeTap | **Black** rune, Aum (not pink) |
| HarvestPlants | Green rune, shears (modern registry id `harvest`) |
| Ignition | Orange rune, flint and steel |
| Drought | Orange rune, sand, dead bush |
| Telekinesis | Purple rune, sticky piston, **chest** |
| Attract | **Black** rune, iron ingot (not green) |
| Repel | White rune, water bucket (not purified Vinteum) |

All actual spell-part datapack JSON is modified while retaining mana, effects, affinities and associated source. Each recipe has a dedicated Forge GameTest against the `SpellDataManager` registry-loaded in the server, checked position-by-position.

CP3 now has **19 newly restored bytecode-audited original recipe sequences** across v0.77 and v0.78, in addition to previous CP1 original recipe restorations, with 19 direct recipe server tests and three actual Etherium node persistence tests. CP3 remains PARTIAL until the other historical recipes and Survival scenarios are passed. Stack on [PR #45](https://github.com/kerojero14/MC-ECLIPSE/pull/45).

**Forge release readiness:** v0.77 predecessor has a successful Forge build and a running gameTestServer check; do not claim all runtime tests pass until CI confirms.
## Measured Forge acceptance (actual CI)
The v0.78 runtime test server successfully executed **124 tests**: 123 passed,
one required test (Ice Guardian ritual fixture) failed. All **19 new CP3
spell-part recipe GameTests** from v0.77 and v0.78, plus the **3 real
Etherium provider bind/unbind/load GameTests**, reached completion successfully.
This is confirmed by actual GitHub Actions runtime logs; static Python
checks are NOT counted as passing Forge tests.

The fixture's centre was Minecraft sandstone and its rail Inlays had
autocomputed incorrect directions. The latest v0.77/v0.78 patch clears the
centre and reapplies all eight original rail shapes after placing the
3×3 floor. That latest patch needs its own runtime green check.
The historical rune ring itself and the Ice Guardian cold-biome
requirement are **not** disabled.

CP2 full 119-class semantic parity and manual two-player Survival are
still unverified despite the green Java17 Forge compilations.
