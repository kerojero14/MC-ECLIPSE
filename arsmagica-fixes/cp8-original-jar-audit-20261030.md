# CP8 original JAR audit (2026-10-30)
Source: user-provided ArsMagica2-1.10.2-1.5.1-19.jar, inspected with zipfile and javap. This is an audit, not a Forge 1.20.1 implementation or test.

## Original classes confirmed
- `am2.items.ItemFocusPlayer`: `getFilterClass()` returns `net.minecraft.entity.player.EntityPlayer`.
- `am2.items.ItemFocusCreature`: `getFilterClass()` returns `net.minecraft.entity.EntityCreature`.
- `am2.items.ItemFocusItem`: `getFilterClass()` returns `net.minecraft.entity.item.EntityItem`.
- Additional original classes: `ItemFocusCharge`, `ItemFocusMana`, `ItemFocusMob`, `ItemFocusLesser`, `ItemFocusStandard`, `ItemFocusGreater`, `ItemFlickerFocus`.
- `ItemSpellStaff` implements `onUsingTick`, `onItemUseFinish` (obfuscated `func_77615_a`), `getMaxItemUseDuration` (`func_77626_a`), `onItemRightClick` (`func_77659_a`), `setSpellScroll`, `copyChargeFrom`, and `getItemUseAction` (`func_77661_b`). Therefore the original explicitly supports a held-use lifecycle; instantaneous-only port casting is incomplete.
- `ItemBoundBow` has release-use handling (`func_77615_a`), `maintainCost` and `onDroppedByPlayer`.

## Required next implementation gates
1. Register Player, Creature and Item filter foci once, with exact `instanceof`-equivalent semantics and real consuming-machine/operator hooks. Avoid fabricated recipes until original `getRecipeItems` is fully decoded.
2. Staff: implement start / per-tick / release use on both sides with server-authoritative spell casts, correct mana/charge accounting and robust NBT validation. Compare original `javap -c -p` bytecode for behavior and constants; don't claim historical accuracy from names alone.
3. Bound bow: inspect ammo and projectile creation, no ghost shots or duplication; shield and unbinding must be tested.
4. Apply patch series to actual Forge 47.4.10 / Java 17 sources, run compilation and GameTests plus dedicated-server and Survival tests.

**Status: CP8 NOT completed; this audit only establishes grounded contracts.**