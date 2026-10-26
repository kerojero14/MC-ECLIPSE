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