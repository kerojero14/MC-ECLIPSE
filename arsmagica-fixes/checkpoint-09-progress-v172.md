# CP9 – Guardian Boss AI Restoration, first implementation pass v1.72

Date: 29 October 2026 · Minecraft 1.20.1, Forge 47.4.10, Java 17 · modid `arsmagicalegacy`

**CURRENT STATUS: CP9 IN PROGRESS – SOURCE ONLY. Not compiled, GameTests not run, no real Survival or 2-player boss fight, no finished JAR.**

## Original evidence and starting point

Historical original: `Mithion/ArsMagica2/src/main/java/am2/bosses/` and `bosses/ai/`; previous JAR audit of user-supplied `ArsMagica2-1.10.2-1.5.1-19.jar`. Original inventory: **10 Guardian bosses and 30 files in `bosses/ai/`**. Of those 30, one is a disabled/commented-out `EntityAIEndergrip` and one `ISpellCastCallback` is an interface, not an extra attack.

The 1.20.1 upstream already has all 10 registered boss Entities (Air, Arcane, Earth, Ender, Fire, Ice/Winter, Life, Lightning, Nature, Water), a ServerBossEvent health bar, GeckoLib animations, and ~24 modern Boss AI classes with many existing attacks. **Do NOT register the Guardians again.** The 30-source-file audit (including partial equivalences, interfaces and non-functioning historical source) is recorded at `CP9_ORIGINAL_BOSS_AI_MATRIX_v169.json`. A matching class alone is not evidence of combat parity.

## New real CP9 source patches

1. **v1.67 – Nature Guardian Shield Bash** (original `EntityAIShieldBash`): actual non-boss living entity targets within a directional area, 2 melee damage, 4 horizontal / 0.325 vertical knockback, server-to-client motion flags, particle telegraph. Reuses existing Strike Geo animation instead of referencing a missing file.
2. **v1.67 – Lightning Guardian Bolt Strike** (`EntityAILightningBolt`): 7-tick attack windup, within 20 loaded/visible blocks, 80% direct 3 damage, electric particles and original attack sound, passenger/flight interruption for non-creative targets. No terrain-burning lightning entity.
3. **v1.68 – Fire Guardian Dive/Nova** (`EntityAIDive`): 300-tick cooldown, real 30-tick spinning/leaping/swooping action, server-side 2-damage fire nova and 3 sec fire, particles/sounds. Corrected existing damaging passive flame shield from **8/tick to historically documented 2/tick**, now server-only, and restored healing on fire damage.
4. **v1.69 – Ender Guardian Protect** (`EntityAIProtect`): 35-tick protective action triggered only after a recent successful hit; extinguishes fire and removes harmful potion effects, without inventing free immunity. Uses existing `LONG_CAST` animation; effective cooldown.
5. **v1.70 – four actual Forge GameTest methods defined**: Shield Bash forward hit+knockback, no behind-the-back damage, Fire Nova damage+burn, Ender Protect removes poison but retains positive speed effect. **All are unrun**.
6. **v1.71 – original common boss drops for all 10 Guardians**: existing upstream loot tables previously dropped exactly one affinity essence, no Infinity Orb. Port now uses original 0–3 matching-affinity essence roll, plus a **player-kill-only Infinity Orb** with original per-boss red/green/blue tier. NBT item key `arsmagicalegacy:skill_point` is verified against upstream `ISkillPointItem`. RARE ORIGINAL 30%-CHANCE EQUIPMENT IS NOT YET PRESENT; do not insert unregistered items.
7. **v1.72 – Ender Guardian Rush original single hit**: existing modern `EnderRushGoal` inflicted 8 damage and healed its boss by 4 **every attack tick**, substantially divergent from original. Replaced with a 30-tick action (rush window 18–30), maximum 5-block steps, one 15-damage hit, 200 heal **ONLY if that hit kills**, 60-tick cooldown and bounded collision/chunk/world-border checks.

## Fixed critical integration blocker in BOTH workflows

The final original audit found the CP7 v1.39–v1.43 scripts **duplicated** after CP8 v1.66, where v1.39 would fail because files were already created and Gradle version was no longer v1.38. The duplicate second block was removed in both manual-only workflows **without** removing the original correctly ordered CP7 pass. CP9 v1.67–v1.72 has then been appended exactly once after CP8 v1.66. **No GitHub Actions triggered.**

## What is still OPEN before claiming CP9 completion

- Apply ALL scripts from baseline to v1.72 in one real checkout and compile Java 17 with Forge 47.4.10; read actual compile errors. The static gate `test_v172_cp9_boss_ai_source_gate.py` was staged but NOT executed.
- Run the four new Forge attack GameTests, all existing boss-spawn / ritual / damage / goal / projectile / animation tests, and a two-player real combat acceptance for all ten.
- Verify `BossNearestAttackableTargetGoal` / Water clone targeting semantics, summon minion ownership and cleanup, all 30 historical AI files and their real behavior equivalents (the matrix is an AUDIT, not 100% functional coverage), boss death / boss bars / world-save/restore.
- Restore the rare original 30% gear drops: **Fire Ears, Nature Scythe, Earth Armor, Water Orbs, Lightning Charm, Ender Boots, Winter Arm, Arcane Spellbook, Life Ward and Air Sled**. Some are not registered in the current 1.20.1 base, and `Air Sled` overlaps travel CP12. Do not replace missing real gear with decorative placeholders.
- Historical boss damage formula/resistances, move constraints/ground/flight, individual special attacks and properly synchronized sound/particle/GeckoLib animations must be checked individually. No invented forced second boss phase should be mistaken for original 1.10.2 behavior.
- Multi-mod anti-grief (fire/terrain modifications), chunk unload, death/disconnect, LootTable functions under Fabric? Target is Forge only, 40+ modpack, multiplayer.
- User original 1.10.2 binary has not been fully re-decompiled during this CP9 pass; historical public 1.7.x sources are not necessarily pixel/behavior identical.

**CP9 remains PARTIAL but meaningfully progressed: new server combat and real 10-boss common loot.**
