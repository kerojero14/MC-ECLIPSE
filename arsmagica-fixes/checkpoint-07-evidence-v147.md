# CP7 v1.47 – source evidence (28 October 2026)

**Release state: SOURCE ONLY.** Forge 47.4.10 / Java 17 compilation, GameTests and Survival / 2-player test **not executed**. No JAR created.

## Implemented in v1.47 patch
- `EclipseKeystoneDoorBlock`: overrides vanilla `getStateForPlacement` to clear `POWERED` and `OPEN`; ignores redstone-driven `neighborChanged` while keeping key-authorized hand toggling.
- `EclipseKeystoneTrapdoorBlock`: same redstone placement and update protections; normal support/shape update logic remains inherited.
- `EclipseSpellSealedDoorBlock`: initial placement no longer becomes OPEN from neighboring redstone; its previously staged no-redstone neighbor override remains.
- `EclipseKeystoneBreakProtection`: chest, door, trapdoor and spell door break checks fail closed if expected BlockEntity is missing, when a valid player has no matching key. Authorized keys still permit the break.
- New `test_v147_cp7_source_gate.py` checks eight more source conditions, retains 24 **defined, not executed** CP7 Forge GameTests.
- Both manual-only integration workflow files were amended to apply v1.47 and invoke the newest gate **later**; no GitHub workflows were triggered.

## Unverified details that still block the CP7 checkbox
1. Actual item placement under a powered redstone source: both door halves, trapdoor and sealed door.
2. Authenticated player toggles after place, with/without redstone; no unauthorized entry via power input.
3. Break protection, including upper-half break, empty/malformed NBT and missing/corrupted BlockEntity.
4. Spell cast/component listener, real SpellItem setup, 10-tick sequence and 40-tick open/close.
5. Same-dimension gateway, extension cross-dimension gateway, no loading of unavailable target chunks, safe player exit and prevention of teleport loops.
6. World-save/restart, two players, Forge/Java compile and GameTest results; full CP7 historical recipe and GUI parity.

The original baseline is ArsMagica2-1.10.2-1.5.1-19.jar. Cross-dimension portaling is a deliberate extra, not a claim of 1.10.2 parity.

**Playability roadmap:** `ROADMAP_SPIELBARKEIT_CRITICAL_PATH.md`. CP7 adds secure gameplay but isn't a prerequisite for the earliest basic spellcraft Survival loop, as long as enabled CP7 systems work safely.
