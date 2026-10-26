# CP2 v0.75 – Last registered original spell families (Forge 1.20.1)

**Original artifact SHA256** `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

## Original Java bytecode reference

Inspected via `javap -c -p`: `am2.spell.component.Accelerate`, `Appropriation`, `Freeze`, `ManaLink`, `ManaShield`, `am2.spell.shape.Binding`, `Toggle`, `am2.spell.modifier.Radius` and `Speed`. The 1.20.1 source overlay already has a real `Binding` shape, as independently confirmed by its use in v0.48–v0.50.

## What the v0.75 source overlays implement

- `EclipseOriginalManaLink`: original spell's zero intrinsic mana cost and toggle link target↔caster. Each target persists its caster UUID list; linked donors provide mana only within 20 blocks, in the same loaded dimension and while alive. Spell affordability considers donors and server spell casting spends recipient mana first, then nearby donors. No linked donor-chain recursion, capped at eight donors.
- `EclipseOriginalFreeze`: fluid source water to ice, source lava to obsidian, flowing lava to cobblestone, plus a 600-tick Slowness effect, duration and strength modifiers.
- `EclipseOriginalAccelerate`: original x1.6 mob movement-speed scaling, plus a 50% random-tick acceleration for eligible targeted blocks.
- `EclipseOriginalManaShield`: caster's actual mana is consumed and converted to finite shield points, consumed through `LivingHurtEvent` instead of permanent free resistance. Original base 0 mana; conversion uses current mana /250 with buff power.
- `EclipseOriginalAppropriation`: captures a non-player living entity into the actual spell item's NBT, allows server-side recovery at a valid unloaded-safe/world-border-safe/collision-safe position, and clears stored data **only after** successful spawning to mitigate accidental duplication. Rejects other players, mounts/passengers and excessively large NBT.
- `EclipseOriginalToggle`: actual persisted on/off switch on spell items and capped server-side active-effect upkeep using mana and burnout; current form lacks verified parity with the old `runningStacks` system for every spell type.
- `Radius`: distinct from Range, registry stat SIZE and original numeric factor 0.7.
- `Speed`: distinct from VelocityAdded, stat SPEED and original numeric factor 2.6.
- Eight actual Oculus skills with source-backed parent identifiers, per-part 16×16 icons and EN/DE localization.
- Historically correct **item identities** are retained as concrete ingredient requirements. ManaLink requires Battery, Essence Conduit, real Crystal Wrench and Mana Focus. ManaShield requires Mana Focus and original Mage/Battlemage armor variants. Items still missing from CP4 are represented with unsatisfied item tags rather than invented substitutes. This prevents accidental rune-only crafting, and enables exact datapack linkage when missing items are restored.

## Automated checks added

- Five Forge GameTests for ManaLink toggle/self-protection, Freeze block/entity effects and finite ManaShield damage absorb.
- Two Forge GameTests for actual Toggle spell item state and insufficient-mana stop.
- Static checks for five components, two modifiers, six guarded recipes and eight Oculus skills.
- Both CI workflows apply all v0.75 scripts in order and then re-run the 119 original-class registry/data/semantic audit.

## Known gaps that prevent a truthful CP2 release

1. **No v0.75 Forge compilation or in-game run has been observed.** Source patches are written; not proven working gameplay.
2. The 1.10.2 original **Mana Battery, Essence Conduit, Mana Focus and some other original crafting reagents** still do not have actual registered item providers in the 1.20.1 mod. Their recipes remain intentionally uncraftable, instead of faking ingredients. This is an actual CP4 prerequisite.
3. Source semantics not yet live-verified: original Toggle running-stack lifecycle; exact item IDs for some old SRG recipe constants; event protection / grief permissions for transmutation; every component and modifier’s distinct effect over complete shape combinations.
4. Reconstructed item components need Forge runtime and multiplayer verification for NBT persistence, crash safety and exploit resistance.
5. CP2 has 119 historic classes, of which `MissingShape` and `MissingModifier` are historic sentinels, not playable spells. The newly generated semantic matrix explicitly distinguishes class, registry, JSON and tested gameplay. **Registering 117 historical playable parts is not equivalent to 117 passing end-to-end gameplay tests**.
6. No verified playable .jar produced by this branch.

**Status remains CP2 PARTIAL.** Next concrete tests: CI Forge Java17 build → all GameTests → proper multiplayer Survival and original-recipe unlocks; do not declare 100% until those evidence gates pass.
