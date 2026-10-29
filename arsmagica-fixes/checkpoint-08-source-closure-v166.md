# CP8 – Source checkpoint v1.66 (29 October 2026)

**Project:** MC Eclipse Ars Magica 2 → Minecraft 1.20.1, Forge 47.4.10, Java 17, `arsmagicalegacy`.

**Checkpoint reached: CP8 FEATURE SOURCE-CLOSED at v1.66; not BUILT, VERIFIED or release-ready.**
All new CP8 source patch scripts and integration steps are in the branch. Neither the patch chain against an actual upstream checkout nor a Forge build, GameTest, Survival test or final JAR was executed in this pass; **GitHub Actions remain manual-only and were not triggered.**

## CP8 concrete implementations

### Core original Foci preserved / added
- v1.51 corrected an initial double-registration by **reusing** all five preexisting CP3 v0.83 original Focus registry IDs, recipes and original 16x16 sprites (Lesser/Standard/Greater/Mana/Monster); actual tier APIs Lesser=0, Standard=1, Greater=2.
- v1.52 Charge Focus, its crafting pattern `CFC`, and the already implemented CP5 Calefactor/Reconstructor focus consumers. Historic machinery-charge icon sourced from this repo's recovered original asset.
- v1.56 Player/Creature/Item target Foci use real distinct registered Java items with Entity predicates. Matching uses Player, PathfinderMob (1.20.1 analog of old EntityCreature), ItemEntity, Enemy. All available in Creative, no arbitrary match by name.
- v1.61 installs seven **original publicly available AM2 source PNGs**, not fake vanilla icons: three target Foci and four staff variants. **Do not claim** the user-supplied 1.10.2 JAR is pixel-identical without comparing the actual uploaded binary.
- v1.62 restores original-inspired target-Focus recipes and adds clearly marked **port-specific**, usable tier-staff crafting. Source ItemFocus recipes in older public repo contain undefined ingredient symbols; those are mapped to actual items instead of copying an impossible JSON recipe. Player Focus uses a Forge NBT Life-affinity essence ingredient.

### Actual bound equipment
- Earlier CP2 patches (v0.48–v0.50) already implemented bound sword, pickaxe, axe, shovel, hoe, bow and shield extension with binding catalyst NBT, bow projectiles, and spell casts. CP8 preserves these, restores Creative discoverability (v1.54), and does **not** create duplicate item IDs. Actual multiplayer combat / shield / arrow survival verification remains open.

### Spell Staff and Magitech Staff
- v1.53 real server-owned spell binding, actual Spell NBT copied without consuming the spell, capacity and successful instant casting.
- v1.55 real channeled casting via `getUseDuration`, `startUsingItem`, `onUseTick`; real staff charge debit on successful cast only; explicit reagent check+consumption, paid player-mana recharge, fail closed when NBT missing or corrupt.
- v1.59 proper burnout checks/increment and Spell XP/affinity award for successful casts, fixing the previous `ISpell.cast(consume=false)` loophole.
- v1.58 Magitech Staff: authentic recipe pattern `" GT"/"G G"/"GG "` and server-only battery/conduit diagnostics without force-loading chunks or consuming energy.
- v1.66 **historical AM2 Staff NBT fields** `spell_to_cast`, `current_charge`, `spell_name`, with **read-only aliases** for previously saved CP8 custom fields `cp8_staff_*` and no free charge injection.
- Modern port's charge capacities 500/1000/2000 are **not claimed as recovered 1.10.2 original values**. The public AM2 repository only exposes Magitech as a stand-alone staff registry item; additional three-tier staff item IDs and recipes are explicit gameplay extensions. Original-staff upgrade stages and power network charge integration require additional historical verification.

### Historical Seer Stone: the missing real Focus consumer
- v1.60 actual registered block, block entity and physical five-slot inventory; tier Focus search radius 5/10/15, filter Focus target classes, three ordered Keystone rune slots, optional inverted key matching, every-20-tick server entity scan, redstone output, NBT survival and item drops on break.
- Seer Stone requires **real LIGHT Etherium from a loaded CP4 Mana Battery**, so it cannot detect without power. Its preliminary no-force-load battery route is limited to an immediately nearby battery (within 6 blocks), rather than the full original relay network; historical energy rates / visual animation remain to be verified.
- Historical Seer Stone shaped recipe `" E "/"SRS"` with Ender Eye, stone, redstone recovered from public `BlocksCommonProxy`.
- v1.64 Forge MenuProvider, full **five real slots** and 36 player slots, server-side transfer validation, and original public Seer Stone GUI PNG; empty-hand right click opens the menu. Historical exact GUI pixel layout not yet manually compared in game.

### Tests and explicit limits
- **27 CP7 Forge GameTests defined** in prior checkpoints, **11 CP8 Forge GameTests defined** by v1.65 (four Focus/Staff, five Seer mechanics, two Seer GUI). **38 relevant defined; zero confirmed executed.**
- `test_v166_cp8_final_source_gate.py` is the latest source-only gate. The manual-only integration and diagnostic workflows stage all scripts through v1.66 but were not run.
- No JVM compile, Forge startup, real survival NBT migration, player server relog, Seer-powered detection, GUI transfer test, mana/reagent tests, or final JAR.
- **Strict release blockers:** source patch application, Java 17/Forge compile, all GameTests and Survival/Multiplayer checks, exact 1.10.2 art/charge/reagent/Seer relay parity. Do not call CP8 production/feature-fidelity verified.

**Conclusion:** CP8's planned **source feature implementation** is substantially covered and is now frozen as v1.66 for the next integration checkpoint. CP8 is **not functionally or historically certified complete** until actual build and acceptance succeed.
