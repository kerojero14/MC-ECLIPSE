# CP3 v0.80 – Survival mechanics and measurable original fidelity

Original artifact: `ArsMagica2-1.10.2-1.5.1-19.jar`
SHA256: `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.
Target: Minecraft 1.20.1, Forge 47.4.10, Java 17. Mod ID: `arsmagicalegacy`.

## What was implemented

**Resource spending**
- Source `SimpleEtheriumProvider.consume()` now rejects a negative or zero amount, cannot overdraw balance, and sends the callback the *real* paid amount, not the originally requested amount.
- `ObeliskBlockEntity` marks itself dirty when connected spellcrafting consumes energy. The existing saved `etheriumValue` therefore tracks post-payment balances across saves/chunk unloads.
- `EtheriumSpellIngredient.consume()` checks malformed/negative recipe stages and demands valid 0 ≤ actualSpent ≤ requestedAmount. Partially paid recipes retain only the unpaid remainder.
- Five Forge survival acceptance tests exercise the **real ServerLevel + BlockEntities** (Obelisk, Crafting Altar, Lever): negative-energy exploit, overdraft, multi-tick partial payment, spent Obelisk balance restored from NBT, interrupted crafting ingredient queue restored from NBT. These tests must pass in CI before being considered verified.

**Nine further bytecode-derived original recipes**
- Slowness: green rune → slimeball
- AstralDistortion: purple rune → Eye of Ender
- Rift: white rune → purple rune → chest → Eye of Ender
- WateryGrave: blue rune → stone → leather boots
- Flight: white rune → nether star → ghast tear
- WizardsAutumn: oak sapling → green rune → stick → iron ingot
- DivineIntervention: purple rune → red bed → ender pearl
- EnderIntervention: purple rune → obsidian → obsidian → flint-and-steel → ender pearl
- Grow: green rune → bone meal

Nine extra real Forge recipe tests verify the registered Item objects and **each original numbered altar step**, as well as rejecting unrelated Bedrock. Old Nauseate demanded the uncraftable 1.10.2 `Blocks.END_PORTAL` rather than a survival inventory item, so it is **deliberately not replaced by a fake recipe**.

## Quantified completion, excluding handwaving

| Measurement | Verified denominator | Current value | Meaning |
|---|---:|---:|---|
| Original historical spell-part classes | 119 | 119 classified | Historical class inventory, **not** implementations |
| Class `getRecipe()` methods with nonempty ingredient array | 116 | 53 explicitly transcribed | **53.45% proven historical recipe sequences** |
| Historical recipes not yet independently original-audited | 116 | 63 | **54.31% unresolved recipe fidelity** |
| Source resources/registrations | see v0.79 CI | 121 data resources and 121 registered parts in previous runtime source audit | Registry and JSON presence do **not** mean historical mechanic parity |
| Whole restoration project | 16 CP workstreams, many partial/missing | **about 50% estimated implementation** | Judgement with substantial uncertainty; no mathematically verified full-game parity |

`cp3_v080_fidelity_evidence.json` and the source script `v080_cp3_coverage_evidence.py` preserve the full exact list of the 62 covered resources and their recipe-batch provenance. Of the original 119 classes, one (`ScrambleSynapses`) has an empty original recipe and two (`MissingShape`/`MissingModifier`) are abstract sentinel entries without `getRecipe()`.

## CP3 release-blocking work – do not call this 100%

1. Independently reconstruct and verify the remaining **54 historical recipe arrays**, including CP4-dependent real Mana Battery, Essence Conduit, Mana Focus, crystals and affinity-core machinery. Recipes requiring original absent items must not be swapped with vanilla substitutes.
2. All five new survival persistence / Etherium tests need actual successful Java17 Forge GameTestServer output. A successful Gradle compile alone is insufficient.
3. Manual **real two-player survival acceptance**, actual spell book/lectern/altar, ingredient throwing, power depletion and refill, deliberate world-save/restart at unfinished paid step, chunk unload/reload, reconnect and anti-duplication checks. In-world Forge tests simulate NBT reload, not an entire dedicated JVM restart.
4. Ensure all historical spell-part component semantics and modifier interactions, not merely recipe syntax or registry keys, are verified.
5. Remaining independent systems CP4/CP5/CP12 and CP15 cannot be counted as complete from CP3 alone.
6. The GitHub Actions artifact quota may prevent candidate JAR download. The release fallback requires authenticated successful release publishing; verify actual URL/artifact rather than invent one.

**Status: CP3 PARTIAL, v0.80 source integration. Do not claim the mod fully restored or a verified v0.80 JAR until CI and live tests prove it.**

## CP3 v0.80c – Original modifier altar batch (new)

Nine more actual historical ingredient sequences from the user JAR were restored: Bounce (earth essence, slimeball), Duration (air essence, redstone), Gravity (earth essence, compass), Radius (fire essence, glowstone dust, TNT), MiningPower (earth essence, diamond pickaxe), Range (arcane essence, arrow, snowball, redstone), Piercing (ice essence, arrow, emerald), VelocityAdded (ice essence, feather, oak boat, minecart) and RuneProcs (arcane essence, four exact historical runes).

Real Forge GameTests check every numbered ingredient **and the actual NBT-typed affinity essence**. This brings the bytecode-transcribed recipe coverage to **62/116 = 53.45%** with **54 unresolved original sequences**, before CI runtime results. The whole mod's roughly 50% source-level estimate remains an informed approximation, not a passed-parity measurement.
