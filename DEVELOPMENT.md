# ECLIPSE Forge 1.20.1
This development branch is for the independent Ores + Mystery Cases module (not yet the entire core mod).
Target Forge: 47.4.10. Java: 17. Gradle: 8.8.

GitHub Actions builds the JAR on each branch push and uploads it as a workflow artifact.
A passing build does not substitute for Minecraft gameplay and multiplayer testing.

## Integration
The main ECLIPSE Core is being developed separately. Merge sources carefully; do not register a second mod with the same `eclipse` mod ID.


## Case audio – 0.3.2
A reproducible script creates six original OGG/Vorbis audio cues:
case_open, reel_tick, reel_slow, reward, legendary_reward and mythic_reward.
The generated sounds.json defines subtitle keys and CaseSounds registers SoundEvent
instances on the Forge mod event bus. CaseScreen plays them locally when its
server-selected prize ribbon moves and stops. Audio is not sent by the server.
To regenerate locally: python3 generate_assets.py && python3 scripts/generate_case_sounds.py.
Uses ffmpeg. Do not replace the sounds with vanilla UI button clicks.

