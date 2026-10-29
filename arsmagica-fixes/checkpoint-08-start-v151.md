> **Korrektur vom 29. Oktober 2026:** Beim Integrationsabgleich wurde entdeckt, dass CP3 v0.83 bereits fünf originale Foci, ihre Rezepte und Original-PNGs erzeugt. Der zunächst doppelt registrierende CP8-v1.51-Patch ist noch vor Workflow-Ausführung korrigiert worden und upgraded die drei Tier-Foci in place. Die alten Rezepte bleiben erhalten; die alte 1.7.10-Quelle weicht beim Greater Focus vom dokumentierten 1.10.2-Quellenstand (Chimerite) ab. Das originale CP3-Artwork wird nicht ersetzt. Den aktuellen Stand liefert [checkpoint-08-progress-v153.md](checkpoint-08-progress-v153.md).

# CP8 – Focus tier restoration started at v1.51 (29 October 2026)

**Status: SOURCE PARTIAL, not Forge built or in-game verified.**

## Implemented
- New `EclipseFocusItem` with exact historical tier IDs **Lesser=0, Standard=1, Greater=2**, `getFocusLevel()` and a shared tier query from `ItemStack`, for later real machine focus functionality.
- Registry keys `arsmagicalegacy:lesser_focus`, `arsmagicalegacy:standard_focus`, `arsmagicalegacy:greater_focus`; item display names and models.
- Historical source recipe patterns from `Mithion/ArsMagica2` `ItemFocusLesser`, `ItemFocusStandard`, `ItemFocusGreater`:
  - Lesser: `" G "/"GRG"/" G "`, G=gold nugget; R=glass.
  - Standard: `" R "/"RFR"/" R "`, R=redstone; F=Lesser Focus.
  - Greater: `"A A"/"PFP"/"A A"`, A=Arcane Ash; P=Purified Vinteum Dust; F=Standard Focus.
- Restored the historical `" G "/"SKS"/" L "` Spell-Sealed Door crafting requirement with G=Greater Focus, S=Standard Focus, L=Lesser Focus, K=Keystone Door. No temporary Vinteum-substitution there after v1.51.
- CP8-specific static source assertions defined; wired after patch sequence in **manual-only** workflows.

## Remaining for CP8
- Historical **focus PNG textures are NOT embedded** in this patch. The three registered models temporarily point to distinct vanilla sprites; no false claim of authentic art.
- Verify focus progression via actual crafting, JEI, creative inventory and world reload.
- Find and port remaining original focus types (Item/Mana/Charge/Player/Monster/Creature etc.) and their **actual behavior**, not decorative variants. Integrate tier dependent machine effects and later staff/bound equipment.
- Restore all original 1.10.2 textures, GUIs, resources and machine integration with an actual comparison against user's 1.10.2 JAR, not just the older public reference.
- Forge build, GameTests, Survival/Multiplayer checks and eventual final JAR are still pending.

This is the **first real CP8 source implementation**, not proof that CP8 or CP7 is game-verified.
