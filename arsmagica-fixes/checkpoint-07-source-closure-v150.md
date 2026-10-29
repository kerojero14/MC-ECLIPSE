# CP7 – Source closure at v1.50 (29 October 2026)

**Status: SOURCE FROZEN / NOT VERIFIED / not release DONE.** No GitHub Actions started. No Forge Java 17 compilation, 27 Forge GameTests, multiplayer, survival, server restart or JAR build were executed for v1.50.

## Code delivered as part of CP7 (v1.33–v1.50)
1. Keystone Chest: 27 persistent inventory slots, 3 ghost rune slots, matching key in ordinary player inventory, server-validated menu and protected break.
2. Keystone Door and Trapdoor: real vanilla-derived door/trapdoor behavior with 3-rune lock, server menu, original available art/models, key-controlled use, protection against vanilla redstone placement and neighbor-update bypass.
3. Spell-Sealed Door: 3 ghost runes, a real stored Spell item, component-based matching, 10-tick component window and 40-tick timed opening, server-only target event, caster UUID isolation, safe reset/load and protected break.
4. Keystone Receptacles and gateways: historical same-dimension linking, checked remote loaded chunk/valid frame/collision/height/world border, server-side key matching, no arbitrary packet-selected destination, state SavedData cleanup and safe cooldown.
5. Deliberate port **extension** (not historical): cross-dimension, **ServerPlayer-only** gateway teleport to loaded and live keyed target, with valid landing/collision and result check.
6. Original-source-inspired recipes, original recovered CP7 GUI assets, re-registration, 27 Java Forge GameTests **defined**, and static source-gate script.

## Last v1.50 logic
- Gate **source** with `gate.cooldown>0`: no reactivation loop/duplicate Etherium spending while cooling down.
- Same-dimension destination requires `other.code==gate.code` and no cooldown.
- Cross-dimension destination also rejects cooldown.
- Source and destination cooldown set after a successful `ServerPlayer.teleportTo`, not on a false transfer.

## Release blockers intentionally NOT claimed as finished
- Build or patch-application failure could still reveal missing imports, Java API differences and generated resource conflicts.
- 27 CP7 GameTests defined, **0 confirmed executed**, plus actual multiplayer and Survival check.
- Spell component event target and real spell item roundtrip.
- Real redstone placement / external mods mutating protected blocks.
- Portal restart, valid loaded destinations and failure/energy handling.
- All original 1.10.2 textures/materials and behavior not yet audited 1:1; cross-dimension is port-only.
- CP8 replaces the temporary Spell-Sealed Door Focus ingredients. The replacement has now been staged in v1.51 but remains uncompiled.

**Next development checkpoint:** CP8 v1.51 Focus tiers and crafting; the final JAR is intentionally deferred as requested.
