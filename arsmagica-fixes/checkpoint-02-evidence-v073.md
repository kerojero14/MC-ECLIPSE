# CP2 – Original spells: v0.73 Mark/Recall + RandomTeleport

**Reference:** original supplied `ArsMagica2-1.10.2-1.5.1-19(2).jar` SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`; Java bytecode via `javap -c -p` for original `am2.spell.component.Mark`, `Recall`, `RandomTeleport`, `ManaLink`, `Leap`, `ChronoAnchor`.

## Verified original mechanics (bytecode, not hypothetical)

- **Mark**: 5 mana; red rune + empty map; block target sets mark on caster (precise world coordinates and dimension); living target toggles caster mark off/on. Mark is a shared caster state, not per-spell data.
- **Recall**: requires a valid mark on caster; living target only; rejects different dimension and Astral Distortion; teleports target to mark. Restore this priority, keep v0.43 bound-spell NBT fallback solely for migration compatibility.
- **RandomTeleport**: base range 9 modified by RANGE, offset components `(random-0.5)*range`; teleport passes cancelable Forge event in original bytecode; placement seeks safe destination.
- **ManaLink**: historical recipe requires Mana Battery + Essence Conduit + Crystal Wrench + Mana Focus. Because Power Nodes/conduits are unfinished CP4, **ManaLink stays unimplemented**, not replaced by a fake mechanic.
- **Leap**: original uses BuffEffectLeap and ritual-strength durations; a generic vanilla Jump Boost is not a 1:1 replacement. Remains an open CP2 item.
- **ChronoAnchor**: modern registration `temporal_anchor` corresponds to original `ChronoAnchor`; resource presence alone does not confirm equivalent duration/potion semantics.

## Implemented in v0.73

1. Registered functional `arsmagicalegacy:mark` component (`EclipseOriginalMark`), with original red rune/map recipe, 5 mana and no reagents or affinity shift.
2. Mark persists on player's Forge `Player.PERSISTED_NBT_TAG`; non-player entities persist on Forge entity tag. Stores exact double coordinates + dimension and supports clear/toggle. Server executes effects, sends localized status.
3. Introduced a green Oculus Utility skill, 16x16 icon and German/English strings, plus Arcane Compendium entry.
4. Recall now resolves original caster-bound Mark *before* the old spell-NBT mark. Same-dimension safety, chunk/bounding-box protections and original Astral Distortion restrictions retained. Historical block-position NBT remains readable; precise doubles from new Mark are validated before use.
5. RandomTeleport restored range base to 9 and uses Forge 1.20.1 cancelable `EntityTeleportEvent.EnderEntity` for living targets; validates chunk availability, solid floor, whole entity collision, world border, world Y, lava and event-adjusted target. Moves ServerPlayers through their connection.
6. Forge GameTests: three for Mark (block, toggle, persistence), two for RandomTeleport negative destinations. Both build workflows run these after v0.72b, then repeat the full 119-class CP2/3 report.

## Release gate

- [ ] GitHub Actions: Forge 47.4.10/Java17 compilation.
- [ ] All five Forge CP2 GameTests green with all existing tests.
- [ ] Oculus skill purchasable, true Mark + Recall in survival with another living target and correct mana costs.
- [ ] Mark persists across save/leave/reconnect and death; old Recall items still work without duplicate marks.
- [ ] World border, lava, no-loaded-chunks, protected teleport and two-player server tests.
- [ ] Accurate new inventory coverage file `cp2_cp3_original_spell_part_coverage.json` generated in CI.

**Status: CP2 remains PARTIAL.** Source implementations are not proof of full 79+19+21 functional parity.
