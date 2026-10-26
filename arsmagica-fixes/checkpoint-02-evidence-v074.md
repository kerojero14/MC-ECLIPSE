# CP2 v0.74 – Leap, ChronoAnchor, ManaLink and 119-class acceptance

**Original-JAR SHA-256:** `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`

Original Java bytecode inspected (not inferred): `am2.spell.component.Leap`, `ChronoAnchor`, `ManaLink`, `am2.buffs.BuffEffectTemporalAnchor`, `am2.extensions.EntityExtension`, `EntityExtension$ManaLinkEntry`.

## Actual v0.74 implementation

* **Leap:** Original 70 mana, base 600 ticks, AIR affinity shift 0.01, White Rune → Hopper altar sequence. Replaces generic `Effect(MobEffects.JUMP)` with a component configured to take original duration and buff-power modifiers. Uses modern Jump Boost for base jump physics; v0.74b restores the **original hourglass ritual extension**: two valid 11-tile Wizard's Chalk shapes, one Fermented Spider Eye reagent within radius three, +3600 ticks per (buff power + 1), without consuming chalk. Three extra in-world Forge GameTests cover both orientations and incomplete rituals.
* **ChronoAnchor:** Original 80 mana and 600-tick base duration, ARCANE affinity shift 0.15. Replaces generic effect adapter with dedicated timed component. The existing `TemporalAnchorEffect` snapshots position, facing, health and mana, now **preserves snapshot on player/world reload**, verifies snapshot fields, server-side collision, lava/chunk and world boundary checks, uses the ServerPlayer connection teleport and prevents false death-cancellation without a valid snapshot. Discards stale invalid data and avoids a permanent unusable anchor. The modern port additionally restores burnout.
* **Magic Shield:** Fixed dividing damage by potion amplifier 0, which could cause invalid damage values. Effect mitigation now uses `amplifier+1` as divisor.
* Seven new Forge GameTests: Leap tick count, Chrono tick count/snapshot, reload retention, no empty-state teleport; both hourglass orientations and nonconsumption on incomplete ritual. Test scripts and source regressions integrated into both Forge CI workflows.
* **119-part semantic matrix:** `cp2_original_119_semantic_matrix.json` generated against the actual merged 1.20.1 source. The classification marks registry/data presence separately from general adapters and gameplay acceptance. All entries have `behaviour_tested_in_client: false` and `behaviour_tested_in_multiplayer: false` until verifiable tests run.

## Major remaining original-parity blockers

1. **ManaLink (NOT implemented):** historical spell attaches/toggles a link from a living target to caster, 20-block range, and allows target to borrow caster's mana, up to 20 blocks; this requires changing `ManaHelper` spell validation, deduction and maximum mana with no recursion/duplication. The original four-reagent altar recipe also needs Mana Battery, Essence Conduit, Crystal Wrench and Mana Focus from CP4.
2. **Leap hourglass ritual:** source and tests added in v0.74b, but not yet verified on a running Forge server or real Survival client.
3. **Binding and Toggle** original spell shapes are absent in the source-level 1.20.1 name map; avoid guessing equivalence.
4. **Remaining components and modifiers:** Accelerate, Appropriation, Freeze, ManaShield, Radius and Speed need explicit behavioral contracts/real tests. Named aliases `Blind → blindness`, `HarvestPlants → harvest`, `Nauseate → nausea` cannot be counted as proven parity merely from JSON.
5. **Save/reload and multiplayer:** the full 119-feature live test suite, two networked clients, ingredient consumption and side effects are not complete.
6. **Forge compile for v0.74:** no successful run or candidate artifact has been observed. GameTests are added, not claimed executed.

## Release gate

CP2 is **PARTIAL**. It is only **DONE** when all executable original component/shape/modifier classes are implemented, semantics verified with positive/negative Forge GameTests, a full Survival trial and real two-client multiplayer acceptance. The original `MissingShape` and `MissingModifier` are historical placeholders and are explicitly excluded from playable completion requirements, not inflated into implemented spells.
