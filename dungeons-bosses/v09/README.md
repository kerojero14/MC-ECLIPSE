# ECLIPSE Dungeons & Bosse — v0.9 Mystery & Signatures

Minecraft 1.20.1 · Forge 47.4.10 · Java 17 · Mod-ID: `eclipse_dungeons`

## Dungeon expansion

The existing 14 main dungeons are extended using **real Jigsaw NBT structure files**.

- Old mandatory route: entrance → gallery → crossing → trial → arena (5 stages)
- New mandatory route: **entrance → gallery → archive → crossing → crypt → trial → grand arena** (7 stages)
- 14 new archive sets × 3 variants, and 14 new crypt sets × 3 variants
- 14 new grand arena sets × 2 variants, each **31×15×31 blocks**
- **112 new NBT files**, for a total of **396** (284 earlier templates retained)
- Crypts gain webs, traps and tombs; archives gain book stacks, rune locks and discoverable caches
- Existing optional side chambers remain and mystery chest loot tables are added
- Jigsaw depth rises from 6 to 9; maximum center distance is 128 blocks
- 20 worldgen structure definitions retain valid `spawn_overrides`
- Legacy quest sigils, boss IDs, creative eggs, drops and audio IDs stay intact

## 14 unique special attacks

All specials use a server-side **46-tick telegraph**, a dedicated cue for boss animation, and a cooldown:
| Boss | Special | Gameplay |
| --- | --- | --- |
| Bell Keeper | Totenglocken-Echo | Three outward sonic rings, stagger and knockback |
| Ser Kaelor | Eidschnitt | Telegraphed lunge plus blade impact |
| Veyra | Dornengefängnis | Three expanding thorn snares, poison and heavy slow |
| Naerys | Gezeitenbruch | Wave that pushes players away and slows |
| Ormog | Schlackenschauer | Three separately marked molten impacts |
| Ilyr | Sternensturz | Five star impacts with short levitation |
| Solmaren | Sonnenurteil | Charged beam and brief blindness |
| Aureth | Eklipsenbruch | Alternating dangerous arena half, wither |
| Iskar | Wintergrab | Frost ring, slowed movement |
| Velith | Spiegelbeschwörung | Spawns capped existing Mirror Shade elite entities |
| Tharos | Blitzkette | Visual lightning strikes with damage / weakness |
| Morvane | Leerenwechsel | Teleports behind the marked location, darkness cloud |
| Aurelia | Scharlachklingentanz | Three hit waves and bounded on-hit lifesteal |
| Vargun | Kettengalgen | Pulls players, then delivers heavy slam |

Regular attacks, arenas and multiplayer bossbars remain active. Signatures do not break blocks.
Existing encounters are challenging but fair; no cutscenes.

## Quality gates

GitHub Actions installs Java 17, Gradle 8.8 and pinned **Pillow 11.3.0 for generation only**, regenerates every NBT, checks each JSON, compiles the Forge JAR and launches the dedicated Forge server.

**Not yet demonstrated by CI:** all 14 combat behaviors in an actual Minecraft client, complete creative-inventory UX, quality of fighting encounters in multiplayer, and accurate architectural proportions once placed in every biome. Those require game-play testing.

## Separation

This is a standalone `eclipse_dungeons` mod. The repository branches for `eclipse_core` and `eclipse_ores` are not changed.
