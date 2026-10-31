# Paket 1 – CP1 + CP2 – Quellcodefortschritt v2.90

**Datum:** 31. Oktober 2026 · Minecraft **1.20.1** · Forge **47.4.10** · Java **17** · mod ID `arsmagicalegacy`.

**Status: PARTIAL / SOURCE PATCHES STAGED; NOT FULLY DONE.** Builds and Forge GameTests are deliberately deferred to the final CP15 JAR acceptance requested by the user. v2.90 has NOT been compiled or played.

## CP1 – Inscription Table / first spell

Baseline preserved: the original v0.70/v0.72b fixes to Book & Quill conversion, normal click/Shift-click, client/server synchronization and recipe finalization are unchanged.

**v2.87:** Reject negative or out-of-range slot indices and stale/distant menu access in `InscriptionTableMenu.quickMoveStack` before indexing the slot list. This prevents an additional menu-specific server crash path.

**v2.87:** `InscriptionTableScreen.onSlotChanged` clears the editor and blocks stale `onClose()` synchronization whenever an occupied recipe slot becomes empty. Previously its clearing was conditional on `menu.getSpellRecipe().isValid()`, which may already have been reset by the server before the slot update reaches the client, leaving an old spell draft to be re-sent. Do not modify the original normal/Shift-click book conversion.

The two new Forge tests cover negative/out-of-range quick-move indices and a completely full player inventory (recipe/book stays in the table without loss/duplication).

**CP1 remains open** until a real fresh Survival player goes Arcane Compendium → Oculus → Inscription Table → written recipe → Crafting Altar → Spell and proves save/reload and two-player behavior. The new client GUI change specifically needs a live client click test.

## CP2 – safer original spell-part evaluation

Baseline retained: 79 original spell component classes + 19 shape classes + 21 modifier classes (119 total **including historical sentinel classes**), existing legacy binding/shape logic, and the 119-row source/recipe status matrix. No duplicate RegistryObjects or dummy spell registrations were introduced.

**v2.88:** `Spell.partsWithModifiers` now exits safely when the component modifier list is empty and guards the shape-group last-element access against an empty group. It preserves the previous modifier merge and removes no valid spell components. This prevents malformed/legacy Spell-NBT from directly causing a list-removal/getLast crash in this method. Semantics for invalid spells are intentionally non-castable.

The three new Forge tests cover empty spell stack, empty shape group, and an ordinary valid Projectile+Dig spell retaining modifier handling.

## Integration evidence (v2.89-v2.90)

- Five new Forge GameTest methods staged in `src/main/java/.../test/EclipseCP1CP2FinalSafetyGameTests.java`.
- Fail-closed script `v290_cp1_cp2_safety_source_gate.py`: checks Java source guard markers, old first-spell logic, test count, and writes `cp1_cp2_v290_safety_source_evidence.json`.
- Integrated after CP14 v2.86 in the sole full `.github/workflows/arsmagica-legacy-integration.yml` chain. Version after source gate: `1.5.0-restored.290`.

**Explicit limits:** No evidence of successful Python patch application on the full layered checkout in this turn; no new Forge compile, no new GameTest execution (5 written / 0 executed), no all-119 gameplay proof, no Minecraft GUI or multiplayer smoke. A source gate tests anchored markers, not runtime functionality.

## Open before full original fidelity
1. **CP1:** fully repeatable first-spell crafting in untouched Survival, current Oculus/Compendium validation after reload; test failed output when inventory full and quick-move in real UI.
2. **CP2:** verify each of the 119 historical spell-part classes against the actual port behavior, including combinations, special effects, permissions, mana/burnout/reagents, projectile/shape-group boundaries, and damaged/legacy NBT.
3. **CP15:** run the entire patch chain from v0.36 through v2.90, actual Java17 Forge build, all Forge GameTests and dedicated server/client; fix any failures **before** declaring playable or claiming CP1/2 DONE.

**Next user-requested source work:** Paket 2 = CP3 + CP9 (altar recipes / ten Guardian bosses).
