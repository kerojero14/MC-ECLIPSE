# Ars Magica Restored – CP4 source milestone v0.92

**Date:** 2026-10-27 · **Platform:** Minecraft 1.20.1 / Forge 47.4.10 / Java 17 · **Mod-ID:** `arsmagicalegacy`. Working PR #48.

**Reference:** actual provided `ArsMagica2-1.10.2-1.5.1-19.jar`, SHA256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`. For original battery, `javap -c -p am2.blocks.BlockManaBattery`, and for power nodes, `am2.power.PowerNodeRegistry`, `am2.power.PowerNodePathfinder`, `am2.blocks.tileentity.TileEntityManaBattery`, and `TileEntityEssenceConduit` were directly inspected.

## Implemented source since CP4 v0.89

### v0.90 – predictable provider priorities and persisted fair power scheduling

- Added `EclipsePowerNodePathfinder.distanceInHops(Level, source, destination)` with **0 hops for a direct <=10-block link**, positive hops for active Essence Conduit hops, and **-1 for disconnected/unloaded** routes. Its existing boolean `connected` now uses this single authoritative search instead of duplicate logic.
- The existing max-96-relay / max-8-hop / max-8192-block-entities limits and no-force-chunk-loading protections stay active.
- Battery collects only live loaded, connected source capabilities, orders them by **ascending shortest conduit hop count** and then stable source position.
- For sources **with the same priority/hop count**, a deterministic **round-robin** rotation allocates the combined 1,000-Etherium intake budget fairly over consecutive requests. An early sorted source may no longer monopolize this tier.
- Priority cursor `cp4_generator_cursor` stored in the Battery's real block-entity NBT and restored across chunk unloads and server restarts.
- **3 new Forge GameTests:** two equal-hop Obelisks share two 1,000-Etherium requests with no net energy creation, cursor saved/restored, direct link reports 0 relay hops.
- This is a **hop-based approximation** of AM2's original A* distance-weighted path selection, not a claim of byte-for-byte identical A* path costs.

### v0.91 – original conduit-on/off visuals

- The **actual original 1.10.2 JAR** contains `assets/arsmagica2/textures/blocks/custom/essenceConduit.png` and `essenceConduitUnpowered.png` (64×32 atlases).
- Extracted matching 16×16 powered/unpowered atlas regions (X=32..47,Y=16..31) **losslessly** into `essence_conduit_enabled.png` / `essence_conduit_disabled.png` with SHA256 respectively `644bae33cb0485c8b3f543c2977ddc7b6d419fa4c92c0362d393624df4c960d9` and `ca24958e3b7ff1bfe5e511d53d6095d336bc44b2217105a005772649936da57b`.
- The registered Conduit block now uses `BlockStateProperties.POWERED`. Placement and neighbor Redstone changes update the state; `blockstates/essence_conduit.json` maps powered/unpowered to separate genuine-pixel Forge block models.
- The Conduit BlockEntity's existing `mayRelay()` remains the server authority for the currently implemented Redstone-gated-network behavior.
- **2 new Forge GameTests:** powered/unpowered state changes and reestablishing powered visual state after block placement next to Redstone.
- **Historical divergence to resolve:** original `TileEntityEssenceConduit.canRelayPower(PowerTypes)` bytecode returns true unconditionally, while `canRequestPower()` is disabled by Redstone. Our v0.82–v0.91 network currently treats Redstone as disabling relaying too. The full original 3D TESR/rotation animation also remains unported. Do not call it exact visual/gameplay parity yet.

### v0.92 – original Mana Battery comparator and persistent pickup

- The original `am2.blocks.BlockManaBattery` provides comparator output calculated as **`floor(15 × charge / 250,000)`**, with an analog-signal capability always enabled.
- The Forge block now implements `hasAnalogOutputSignal` and `getAnalogOutputSignal` using **integer-safe `long` multiplication**, with 0 for empty and 15 for exactly full.
- Both charge deposits and actual Etherium consumption **notify neighboring comparators** after NBT marking, so automation reacts when the battery charges or empties.
- The Battery block loot function additionally copies `cp4_generator_cursor` to its `BlockEntityTag` on pickup; charges/links from the older CP4 loot function are preserved.
- **3 new Forge GameTests:** the 16,666→16,667 first comparator threshold, 249,999/250,000 last threshold, and analog-output decrease after a 100,000-Etherium withdrawal.

## Complete CP4 feature inventory as of v0.92

| Capability | Source milestone | Status |
|---|---|---|
| Mana Battery 250,000 maximum and original crafting | v0.82 | Implemented; compile/runtime pending |
| 1,000 Etherium per battery request per 20 ticks | v0.82, v0.87 | Implemented; compile/runtime pending |
| Crystal Wrench loaded-only links and dimension NBT | v0.87 | Implemented; compile/runtime pending |
| Essence Conduit wireless <=10-block relays | v0.82, v0.88 | Implemented; compile/runtime pending |
| Generator-to-Battery-to-Altar flow | v0.82–v0.89 | Implemented; compile/runtime pending |
| Conduit graph search without chunk generation | v0.88 | Implemented; compile/runtime pending |
| Battery charge/provider/cursor/link save and reload | v0.82–v0.92 | Implemented; compile/runtime pending |
| Black Aurem/Celestial Prism/Obelisk Etherium persistence | v0.85/v0.86 | Implemented; compile/runtime pending |
| Overflow, negative, invalid NBT and anti-dupe guards | v0.86/v0.87 | Implemented; compile/runtime pending |
| Closest-hop priorities and fair equal-tier source scheduling | v0.90 | Implemented; compile/runtime pending |
| Two original Conduit texture states responsive to Redstone | v0.91 | Implemented; compile/runtime pending |
| Original battery comparator and output notifications | v0.92 | Implemented; compile/runtime pending |
| Original 3D Conduit TESR, all rotations and animation | later | **Open** |
| Exact original Conduit Redstone request/relay distinction | later | **Open** |
| Exact 1.10.2 A* weighted routing and powered node exceptions | later | **Open** |
| Fully in-world Survival / multiplayer / server-restart acceptance | later | **Open** |

## Actual test count – authored, not executed

| Batch | Added Forge GameTests |
|---|---:|
| v0.82 | 4 |
| v0.85 | 4 |
| v0.86 | 2 |
| v0.87 | 6 |
| v0.88 | 2 |
| v0.89 | 3 |
| v0.90 | 3 |
| v0.91 | 2 |
| v0.92 | 3 |
| **Total** | **29** |

Both `.github/workflows/arsmagica-legacy-integration.yml` and `.github/workflows/arsmagica-startup-diagnostics.yml` apply the v0.90, v0.91, and v0.92 overlays in sequence and install their static/Forge tests. The `arsmagica-fixes/build_without_actions.py` Codespaces/Linux runner replays the same source-application sequence.

**No Forge compilation, JAR, GameTestServer pass, or Survival acceptance claimed for v0.82–v0.92.** Per project direction, build the release JAR at the very end. CP4 stays **PARTIAL**, despite meaningful new code.
