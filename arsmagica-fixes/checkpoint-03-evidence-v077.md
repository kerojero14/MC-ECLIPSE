# CP3 v0.77 – original spell recipe restoration

Original binary: `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256
`0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

Audited via `javap -c -p am2.spell.component.<Class>` and verified the
`getRecipe()` bytecode. Old SRG/mapped vanilla ingredient constants were
cross-checked before translating to Minecraft 1.20.1 registry IDs.
No rune substitutions are accepted merely to make a spell easier to craft.

| Original class | 1.20.1 resource | Original ordered altar items |
|---|---|---|
| Slowfall | `slow_falling.json` | white rune → feather |
| Regeneration | `regeneration.json` | blue rune → golden apple |
| Shield | `shield.json` | blue rune → iron chestplate |
| Blink | `blink.json` | purple rune → ender pearl |
| Dig | `dig.json` | iron shovel → iron axe → iron pickaxe (NO rune) |
| CreateWater | `create_water.json` | blue rune → water bucket |
| Fling | `fling.json` | white rune → piston |
| GravityWell | `gravity_well.json` | green rune → string → stone |
| PlaceBlock | `place_block.json` | stone axe → stone pickaxe → stone shovel → chest (NO rune) |

The v0.77 Python patch modifies the actual generated datapack JSON in the
stacked Forge source, preserving existing effect data and mana/affinity
metadata, and writes `cp3_v077_nine_original_recipes.json` documenting
replaced and unchanged entries.

Nine **dedicated Forge GameTests** query the actual server-loaded
`SpellDataManager` for each part and verify every ingredient position,
stack count and registered Item identity (not static JSON alone).
The workflows include both static JSON checks and compiled runtime tests.

## Forge release gate

The v0.76 predecessor compiled and structurally verified a Forge 47.4.10
Java 17 JAR successfully, but its Actions artifact upload failed due to
GitHub Actions storage quota; this does not mean runtime parity has passed.
The CI stage has now been reordered to run GameTests and server startup
*before* the optional failed artifact upload.

v0.77 cannot be marked CP3 COMPLETE until the full 119-part recipe reference
is reconciled with 1.10.2, including historical item metadata/potions,
ordered Etherium stages, altar/multiblock state and energy consumption,
reconnect/cancel/failure refund, all recipe GameTests and real Survival
client/server tests. Historical CP4-specific items (Mana Battery, Conduit,
Mana Focus) remain a real dependency. Source compilation is necessary,
not sufficient.


## Runtime GameTest blocker diagnosed and addressed (v0.77b)

The first live v0.76 `runGameTestServer` ran **102 tests with 101 successes
and one failure**: `testiceguardianspawnritual`. The failure diagnostics
proved the Ice Guardian test template had no matched iron-inlay circle at
the snow-golem floor and reported a non-cold fixture biome; all CP2
Mark/Leap/Chrono and other test batches passed in that run.
The v0.77b patch now constructs Patchouli's actual 8-inlay rail-shape
pattern in the test world and fills the test-chunk biome to Ice Spikes,
while the *real ritual requirement* includes explicit cold and snowy
biomes alongside an optional Forge cold tag. The existing negative test
that forbids summoning without the inlay ring is retained.
**v0.77b GameTest green status remains pending CI verification.**
