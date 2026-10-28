# CP7 source evidence – v1.49 (28 October 2026)

**Only source code has been committed.** No GitHub Actions run, Forge build, Java compile, client start, dedicated server, multiplayer acceptance or release JAR is claimed.

## Changes to v1.47
- **v1.48** adds transient `pendingCaster` UUID to Spell-Sealed Door so an event from a different caster resets a partially entered spell sequence. The actual SpellEvent listener now supplies `event.getEntity().getUUID()`. The original two-argument interface is retained only to avoid breaking previously defined Forge GameTests and delegates to a fixed artificial UUID. The caster is cleared on sequence mismatch, expiry, spell change, successful opening, load and world restart.
- **v1.48** requires the selected **same-dimension** Keystone gateway to be non-self, already chunk-loaded, structurally valid and within the destination world border/build height. The landing feet/head blocks must have no collision before Etherium consumption.
- **v1.48** ensures removing a destroyed gateway also clears its SavedData index record if its BlockEntity is missing. Existing active-gate deactivation still applies.
- **v1.49** defines three additional Forge GameTests: two players cannot combine spell parts; a single player can complete a two-part sequence; switching casters cancels partial progress.
- **v1.49** static source gate is wired into BOTH manual-dispatch workflows after v1.48 and v1.49 (the v1.47 gate is preserved as a file but no longer executed in the pipeline).

## Quantified test status
- CP7 Forge GameTests **27 defined** (previously 24).
- CP7 GameTests **0 newly executed / 0 confirmed passing** at this source checkpoint.
- Java 17/Forge 47.4.10 compilation **unverified**.
- World start, save/restart, same- and cross-dimension Portal travel, UI, redstone and two-player behavior **unverified**.
- No current JAR built.

## Release / critical path
- `ROADMAP_SPIELBARKEIT_CRITICAL_PATH.md` remains the mandatory first-playable Survival pathway (PLAY-CP0–PLAY-CP7). Historical CP0–CP15 remain the full-fidelity goal.
- Before marking CP7 DONE: compile with the real upstream/overlay, execute all GameTests and perform at least two-player Survival checks with powered redstone, missing BlockEntity, server restart, item inventory, real spell casts, correct rune orders and loaded/damaged/missing portal frames.
- Cross-dimensional Keystone transport remains a deliberate extension to the original 1.10.2 mod, not historical parity. The Spell-Sealed original Focus-tier crafting material substitution is still pending CP8.

**Latest staged source version:** `1.5.0-restored.149`.
