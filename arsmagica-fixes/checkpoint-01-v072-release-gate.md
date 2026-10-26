# CP1 release-gate evidence – v0.72 / October 26, 2026

## Sources
* Exact original AM2 1.10.2 JAR SHA-256: `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.
* Original bytecode classes examined: `am2.container.slot.SlotInscriptionTable`, `am2.container.ContainerInscriptionTable`, `am2.blocks.tileentity.TileEntityInscriptionTable`.
* Existing Forge 1.20.1 port: official upstream branch `version/1.20.1`, with v0.36–v0.71 restoration layered via scripts.

## Original mechanical parity
Original `SlotInscriptionTable.onPickup` calls `writeRecipeAndDataToBook` on the writable book; its `transferStackInSlot` has separate special handling of books. The 1.20.1 port had a bypass when shift-clicking, repaired in v0.70.

## Confirmed v0.72 defect
`common/handler/EventHandler.rightClickBlock` (server) invoked `SpellRecipeItem.getPageCount(stack)`, which uses `Objects.requireNonNull(ClientHelper.getLocalPlayer())`. A dedicated server cannot provide that client player. This could crash upon opening a valid book on a Lectern.

## v0.72 fix
* Add `SpellRecipeItem.getPageCount(ItemStack,Player)`: validate spell and safely resolve ingredients for the interacting player on either side.
* Use this server-safe overload in `EventHandler.rightClickBlock`; do not open an invalid/empty book.
* Require real valid `spell_recipe` before insertion on Lectern and guard null player in `useOn`.
* Keep old one-argument page-counter overload for client compatibility.
* Run seven Forge GameTests: book->recipe name/shape/component, real normal and Shift-click menu output with server reset, existing Spell Recipe insertion, no duplicate altar wrapper reagents, incomplete book unchanged, and item NBT save/reload.

## Evidence obtained
* The original JAR SHA-256 was verified again locally against actual user upload. Original `TileEntityInscriptionTable.writeRecipeAndDataToBook` bytecode explicitly clears currentRecipe, all shape groups and spell name after a successful written-book pickup. v0.72b now restores this reset and prevents stale client onClose synchronization.
* All four v0.72 server-Lectern insertions matched official 1.20.1 upstream exactly. Eleven v0.72b finalization insertions matched the v0.70-patched menu/screen source.
* Forge workflows apply patch after v0.71, execute regression tests, compile Forge, and (startup workflow) run gameTestServer and dedicated-server smoke.
* **NO successful v0.72 Forge build, user-client Survival playback, or actual two-networked-player verification has been observed in this session**.

## Must-pass manual Survival tests
1. Craft Arcane Compendium or obtain correct pre-existing book, Oculus opens; unlock Projectile + Dig with actual skill points.
2. Place Book & Quill in Inscription Table, drag Shape and Component, set optional name, take real Spell Recipe with normal click.
3. Repeat with Shift-click; same results, exactly one item, no duplicate input book.
4. Incomplete/malformed written book returns unmodified original, never a free spell.
5. Build original multiblock Crafting Altar and power providers. Check recipe on Lectern (dedicated server **must not crash**), require rune once, real reagents in correct order, Etherium and parchment once, no completion without enough material.
6. Confirm emitted **castable Spell Item** with matching NBT and actually cast in Survival; verify mana/reagent consumption, reload persistence, wrong-reagent non-consumption.
7. Test two connected clients, reconnect, world save, server restart, access protection, JEI.
8. Confirm Forge 47.4.10 Java 17, GameTests and `runServer` ready state.

## Gate
CP1 status is **PARTIAL** until automated Forge tests and in-game steps 1–7 have passed; no percentage inflation or release JAR claim.
