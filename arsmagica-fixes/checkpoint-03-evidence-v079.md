# CP3 v0.79 – original altar recipe batch 3

**Goal:** Directly extend survival-playable 1.20.1 Ars Magica with the actual altar ingredient order from uploaded original ArsMagica2-1.10.2-1.5.1-19.jar.

## Original evidence

Original jar SHA256:
`0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

The 1.10.2 `am2.spell.component.<Name>.getRecipe()` bytecode was inspected with `javap -c -p`. Old Items/Blocks SRG names were mapped to explicit 1.20.1 registry IDs and original stack positions. Full source notes and each original-to-modern item are embedded in `cp3_v079_original_recipes.json`.

| Spell part | Original 1.10.2 altar sequence |
| --- | --- |
| Absorption | yellow rune → golden apple → shield |
| BanishRain | blue rune → **gold ingot** |
| Disarm | **orange rune** → iron sword |
| PhysicalDamage | red rune → iron sword |
| Plow | green rune → **stone hoe** |
| Forge | **red rune** → furnace |
| MeltArmor | sponge (previously no craft recipe) |
| Reflect | **white rune** → glass → iron block |
| SwiftSwim | blue rune → raw cod → fishing rod |
| WaterBreathing | blue rune → **sugar cane** |
| Haste | yellow rune → **redstone → glowstone dust** |
| Entangle | **green rune → vines → slimeball** |
| Plant | green rune → wheat seeds → oak sapling → wheat seeds |

These are real spell-part `src/main/generated/data/arsmagicalegacy/spell_parts/*.json` modifications, retaining all prior mana and affinity metadata. MeltArmor had an explicitly empty recipe in the existing 1.20.1 source; the historical one-item sponge recipe restores its unlock path without inventing a substitute.

## Tests added

- 13 Forge GameTests in `EclipseCP3RecipeBatch3GameTests.java`: read actual server-loaded spell-part data, check every numbered ingredient and count, and ensure unrelated Bedrock is not accepted.
- Static consistency verification of JSON, per-step source mapping, original jar SHA, and `mod_version=1.5.0-restored.79`.
- Both Forge workflows run these scripts and package manifest `cp3_v079_original_recipes.json`.

## Last failing prior GameTest: Ice Guardian

v0.78 was **compiled and JAR verified** and ran 124 GameTests, 123 passed. Remaining failed case `testiceguardianspawnritual` had all eight correctly oriented iron-inlay blocks but Patchouli's `validate` still returned false. v0.79b adds a strictly scoped **actual eight-block shape matcher** only for Ice Guardian if Patchouli fails. Other rituals are unchanged; biome requirement remains mandatory; original negative test with missing inlays remains active. Must still pass current CI – no green claim ahead of execution.

## What is not yet complete

CP3 is **PARTIAL**: 32 further recipes across v0.77–v0.79 and 15 earlier CP1 recipes have been addressed (some previous overlaps possible); this is **not** proof that all 119 historical parts have matching altar semantics. Survival client, multiplayer, power consumption/refunds, book locking and all specialty CP4 items require live acceptance. **No v0.79 downloaded or released JAR is verified yet.**

## Rune / parchment transaction boundary (v0.79c)

The historical recipe assembler includes the initial rune and the final
spell parchment in `ISpell.recipe()` for GUI preview, while
`EclipseAltarCp1RecipeSteps.ingredients()` deliberately removes exactly
those two outer stages from the ingredient queue and the actual altar
consumes them separately. Two **new Forge GameTests** now use a real
server-registered Self → Haste spell and assert that internal stages
are exactly `fullRecipe.size() - 2` and preserve identity/order,
plus a negative check that `ISpell.EMPTY` creates no queue.
This guards against double charging and free, malformed spells.

**Evidence state:** Previous v0.79 head `e6254c6` compiled and passed
Forge Java 17 reobfuscation/JAR structural verification. The latest
v0.79c integration commit additionally includes the boundary
GameTests; its compilation and combined runtime GameTests remain
pending. Last confirmed previous v0.78 run: 123/124 passed, only
Ice Guardian ritual outstanding. Do not claim the new matcher is green
until the new GameTestServer run finishes.
