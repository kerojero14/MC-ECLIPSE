# CP14 – GUI/HUD/Animation/Audio Source-Freeze v2.86

**Date:** 31 October 2026 · **Minecraft:** 1.20.1 · Forge 47.4.10 · Java 17 · mod ID `arsmagicalegacy`

**Status: SOURCE-CLOSED CANDIDATE, RUNTIME NOT VERIFIED.** This is the planned CP14 source freeze; do not interpret it as a verified Minecraft feature or a completed release.

## Baseline kept intact
- v2.63–v2.84: Astral Barrier, 5 machine GUI backgrounds, mana/burnout HUD, Broom/Air Sled animation, ten Guardian damage/death clips, original event mapping, Oculus navigation and refreshed skill points, SpellBook slot/NBT bounds.
- Twenty CP14 Forge-GameTest methods remain **defined, not executed**. Earlier CP GameTests likewise need the CP15 full build.
- v2.78–v2.81 alternative, conflicting patch series remains inactive; only the unified v278–v282 series is applied before v283–v284.

## New v2.85: all original sound assets in the actual Forge build
`v285_cp14_original_110_sound_jar_integration.py` uses `AM2_ORIGINAL_JAR`, when supplied, and checks SHA-256 `0f2ee1fd09b7b22f44ea4250120d24534e726986a0b63af5fe689fb03475b006`.

The 1.10.2 JAR contains **89 original sound event entries** referencing exactly **110 OGG samples**. All 110 sample files are checked for OggS signatures and installed under `src/main/generated/assets/arsmagicalegacy/sounds/cp14/original/` for ForgeGradle to package; sample SHA-256 hashes and event→sample paths are recorded in `cp14_v285_complete_original_sounds_evidence.json`. The v2.74 event mapping remains in place and existing OGG files must match byte-for-byte.

The complete sound *files* do **not** imply 89 modern registered triggers or historical 1:1 playback behavior. The modern SoundEvent ID set is unchanged. Unmapped historic contexts stay explicitly unaudited.

**When the original JAR is absent,** the existing functional modern sound bank is preserved. No fallback is misreported as original; the 110/110 import count is reported as zero. The verified original binary is never committed to the GitHub repository.

## New v2.86: source asset gate
`v286_cp14_final_audio_source_gate.py` verifies modern SoundEvent references, sample counts, SHA-256 provenance for the complete import, and truthful no-JAR fallback. It writes `cp14_v286_final_audio_source_evidence.json`, marks Forge/client tests as **not run**, and sets `mod_version=1.5.0-restored.286` only when all source checks pass.

## Release-JAR with originals (CP15)
1. Make the user-owned original JAR available locally to the builder (for example under a private, untracked location).
2. Export the environment variable `AM2_ORIGINAL_JAR` with its absolute path before starting the local build. Example:
   ```bash
   export AM2_ORIGINAL_JAR=/path/to/ArsMagica2-1.10.2-1.5.1-19.jar
   python3 arsmagica-fixes/build_without_actions.py --gametest
   ```
3. Inspect `cp14_v285_complete_original_sounds_evidence.json` and the actual output JAR's `assets/arsmagicalegacy/sounds/cp14/original/` folder. Only a build with the SHA-verified input can claim **all 110 original sound files embedded**. A standalone resourcepack is not mandatory in that case.
4. Execute full Forge GameTests and Minecraft client smoke with multiple GUI scales, audio/music categories, animations, and 2-player survival under CP15. Resolve any failures before declaring DONE.

**Deferred:** Java17/ForgeGradle compilation and JAR integrity, all 20 CP14 GameTests, dedicated server, live GUI pixel/interaction verification, 10 Guardian clips and audio contexts, multiplayer and modpack resource conflicts. **No compiled/played v2.86 JAR is claimed.**

**Planned follow-ups after source freeze:** CP1+CP2, CP3+CP9, CP10+CP12, CP13, then CP15 final validation.
