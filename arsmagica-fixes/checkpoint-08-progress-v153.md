> **Ergänzung v1.54:** Der bestehende `EclipseOriginalCreativeVisibility`-Listener wird im Quellcode um Charge Focus, die drei neuen Spell-Staff-Varianten sowie die sieben bereits implementierten Bound-Gegenstände erweitert. Die Registrierung selbst wird dabei NICHT wiederholt. Kein Forge-/GitHub-Test ausgeführt. [Aktueller Quellcode v1.54](v154_cp8_creative_visibility.py).

# CP8 source checkpoint v1.53 – Focus restoration and functional Spell Staff
Date: 2026-10-29. Branch: audit/arsmagica-v080-cp3-survival-acceptance.
**STATUS: SOURCE PARTIAL. No Forge build, no GameTests, no Survival/Multiplayer verification, no JAR.**

## Important reconciliation from the original CP3 work
The earlier v0.83 CP3 patch **already** introduced five original user-JAR Focus item IDs, original art, and crafting recipes: lesser_focus, standard_focus, greater_focus, mana_focus, monster_focus. The initial CP8 v1.51 attempt would have re-registered three of those items, placed duplicate recipes into a second resource tree and used substitute item models. That was corrected *in the stored v1.51 patch* **before any workflow execution**.

- Existing original Focus IDs and original 16x16 PNG sprites stay in place.
- Lesser/Standard/Greater are upgraded **in place** to `EclipseFocusItem` with tier values 0/1/2; world IDs unchanged.
- All five original CP3 recipes remain in `src/main/generated/data/arsmagicalegacy/recipes`. Especially **greater_focus** keeps CP3's user's-1.10.2-JAR-derived **chimerite** ingredient, not the different older public 1.7.10 `purified_vinteum_dust`. This discrepancy still merits a direct original-JAR audit later.
- The CP7 Spell-Sealed Door recipe now references the three original tier Foci instead of temporary Vinteum substitutes.

## Implemented v1.52: machine + filter Foci
- `EclipseAuxFocusItem`: typed Mana / Charge / Monster roles with a real `Enemy` matching predicate for Monster.
- Upgrades existing Mana and Monster registry entries in place (no duplicate IDs).
- Creates Charge Focus if missing or upgrades its existing registration, retaining the expected `AMItems.CHARGE_FOCUS` reference used by CP5 machines.
- Historical Charge Focus craft `CFC`: glass, Standard Focus, glass.
- Restores charge_focus PNG from previously saved original machinery-charge texture base64 and registers its actual item model (no vanilla placeholder).
- **Functional CP5 link, already coded earlier:** Calefactor recalculates cooking speed/power draw for Charge/Mana Focus slots, Arcane Reconstructor recalculates repairs/etherium per repair for Charge/Mana Focus slots. This commit restores missing item wiring; real machine use has NOT been executed.
- Monster Focus predicate is a source API contract; downstream sensor operators are NOT yet verified to call it.

## Implemented v1.53: real server-only Spell Staff cast
- Three **port-specific item IDs**: `spell_staff_lesser`, `spell_staff_standard`, `spell_staff_greater`. Not claimed to be original JAR registry names.
- Players bind a real valid SpellItem from the offhand with sneak + main-hand use. Binding stores a copied, serialized SpellItem plus name and persistent float charge in staff NBT, without destroying the original spell.
- Real `ISpell.cast` on the server; no fake spell effects. Spell Helper validates stored spell; malformed NBT or unsupported spell fails closed.
- Charge checked BEFORE cast and decremented ONLY after success. Successful cast uses staff charge rather than deducting both staff and player mana; no client-side double spend. Empty charge destroys staff.
- Initial capacity of 500/1000/2000, staff art and controls are **provisional port choices**; not claimed historically accurate. Only **instantaneous** spells are currently supported; continuous/channelling ones reject instead of pretending to work.
- A real original recipe, long-use casting, staff charge/power network recharging, and original animated model/texture still need to be derived/implemented. This is not the end of CP8.

## Existing Bound equipment preserved
CP2 v0.48–v0.50 already defines Bound Sword/Pickaxe/Axe/Shovel/Hoe/Bow and a Shield extension, original altar Binding catalysts, NBT integrity and right-click component casts. Do NOT register them a second time. Remaining CP8 work: validate these variants in Forge (especially Bound Bow projectile ammo, Shield, unbinding), fix any real shortcomings and add runtime regression tests.

## Strict remaining blockers and next step
- Apply all Python patches **in order** and compile on Forge 47.4.10 / Java 17; current v1.53 is not compiled.
- Confirm machine-side Focus items, upper-tier crafts, staff NBT/casts and original recipes in actual survival. Confirm no client/dedicated-server crashes.
- Reconcile historical Focus classes ItemPlayerFocus/ItemCreatureFocus/ItemItemFocus and other Focus roles, including their real consumers; public 1.7.10 source has inconsistent undefined recipe symbols in at least some cases, so do not fabricate a Survival recipe.
- Spell Staff continuous-cast mechanics, exact original charge parameters and resource assets need finishing.
- Completion of CP8 and final JAR remain OPEN. GitHub Actions **not triggered**.
