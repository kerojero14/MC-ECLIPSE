# CP7 evidence – v1.46 (source-only, 2026-10-28)

## Scope
- Patch: `v146_cp7_lock_and_portal_safety.py` (runs after v1.45).
- Static gate: `test_v146_cp7_spell_gateway_source_gate.py`.
- Both manual-dispatch integration workflows now apply v1.46 before invoking the corrected static gate.
- No GitHub Actions workflow was triggered as part of this change. GitHub Actions quota remains reserved.

## Changes
1. Spell-Sealed Door: server tick forces the door closed if its OPEN blockstate is true but no valid countdown (`closeAt < 0`) exists. The original cast sequence and 40-tick expiry remain unchanged.
2. Cross-dimension Keystone: target feet and head positions must pass `ServerLevel.isInWorldBounds` in addition to existing loaded-chunk, world-border, collision, rune-code and authorization checks. Cross-dimension travel remains an explicit non-original extension.
3. Corrected two demonstrably invalid v1.45 static assertions: the generated Spell-Sealed Door overrides `neighborChanged` with parameter `Level level` and consumes unauthorized interaction, not `Level world` with `PASS`; cross-dimension transfers intentionally allow only ServerPlayer, not arbitrary mobs. The corrected gate validates those actual safety requirements, the new guards and version 1.46.

## Evidence level
- GitHub branch contains the patches and workflow staging.
- **No Java 17 / Forge 47.4.10 compilation confirmed for v1.46.**
- **24 CP7 Forge GameTest methods remain source-defined, not executed.**
- No current Survival, server restart or two-player acceptance; no v1.46 release JAR claimed.
- The CP7 Python source gate is not a substitute for actual Java compilation or runtime.
- Original historical Focus-tier ingredients for Spell-Sealed Door crafting remain pending CP8.

## Release acceptance still pending
Apply all upstream overlays, compile on Java 17 / Forge 47.4.10, execute the CP7 and regression GameTests, verify item placement, GUI, lockdown, spell-sequence close, loaded-destination routing, restart, two-player access and parity to the original JAR. Build JAR only at the agreed final release stage.
