# CP1 Addendum – Oculus cannot open with Arcane Compendium (v0.71)

## Source defect (Forge 1.20.1)

In `common/block/OcculusBlock.java`, right-click currently opens the GUI on the **client** only after `MagicHelper.knowsMagic(player)`. `knowsMagic()` checks player level or disabled progression config, **not book possession**. The level normally arrives through `EventHandler.playerItemCrafted()` only if the crafted book's entire NBT matches `getBookStack()`. This leaves an existing Patchouli Compendium (Creative grant / migration / missed crafting event / extra NBT) unable to open the Oculus. The v0.67 patch supplied an instructional message but left the underlying gate untouched.

## v0.71 concrete repair

- `MagicHelper.isArcaneCompendium()`: requires the canonical Arcane Compendium item and matching canonical book NBT keys (other unrelated NBT allowed). Never accept arbitrary Book & Quill or an empty canonical item.
- `MagicHelper.unlockFromCompendium()`: server-only, refuses empty/nonmatching book inventory, runs original `awardXp(player, 0)` first-level progression and normal level-up/capability sync. One-time: `knowsMagic()` becomes true, no repeated free XP.
- `EventHandler.playerItemCrafted()`: real compendium identity matching and server-only crafting path.
- `TickHandler.playerTickServerStart()`: once every 20 ticks, recover an existing book missed by crafting event. No full scan on every tick for already unlocked players.
- `OcculusBlock.use()`: on first right-click, server recovers progression if the player really owns the book; uses the existing registered `PLAY_TO_CLIENT` OpenOcculusGuiPacket rather than trusting an unsynced client-side magic level. Original deny behavior remains if book absent.
- `InscriptionTableBlock.use()`: repair the same prerequisite on its right-click when player owns the book.
- Four Forge GameTests validate authentic book identity, extra benign NBT, ordinary books and stripped book tags.

## Verification

- All nine exact source anchors checked against official upstream `version/1.20.1`, with the known v0.67 Oculus hint applied first.
- `MagicSyncPacket` and `OpenOcculusGuiPacket` confirmed registered as `PLAY_TO_CLIENT` in original 1.20.1 source.
- Full Java compilation, Forge GameTests and manual game interaction **not yet verified**.

## Required in-game acceptance

- [ ] Survival start, obtain Arcane Compendium from normal crafting, first Oculus right-click immediately opens skill GUI.
- [ ] Receive exact Arcane Compendium from Creative / command / older world while magic level 0; server tick or first Oculus click grants level 1 and opens.
- [ ] Save and reload, drop or move book: magic progression remains stored once unlocked.
- [ ] With another Patchouli book or no book at level 0, remains locked; no free spell or levels.
- [ ] Same behavior in two-player multiplayer without client-side progression races.
- [ ] Forge build + all four new GameTests green, then run Inscription Table and first spell crafting acceptance.

**CP1 remains PARTIAL until all acceptance gates pass.**
