#!/usr/bin/env python3
"""Fix verified Forge 47.4.10 loading crash in the v0.36 restoration overlay.

Root cause: a generic Block copied Minecraft candle's lightLevel callback,
which reads CandleBlock.LIT. The generic Block has no LIT property. Block
registration fails, causing secondary false-looking missing RegistryObject
errors for warding_candle and black_aurem.
"""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 arsmagica-fixes/v0361_registry_lifecycle.py arsmagica-upstream")
root = Path(sys.argv[1])
blocks = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/init/AMBlocks.java"
text = blocks.read_text(encoding="utf-8")
bad = "new Block(net.minecraft.world.level.block.state.BlockBehaviour.Properties.copy(Blocks.CANDLE).strength(0.3f))"
good = ("new Block(net.minecraft.world.level.block.state.BlockBehaviour.Properties.of()"
        ".strength(0.3f)"
        ".sound(net.minecraft.world.level.block.SoundType.CANDLE)"
        ".lightLevel(state -> 3))")
if bad in text:
    if text.count(bad) != 1:
        raise RuntimeError("Ambiguous Warding Candle registry target")
    blocks.write_text(text.replace(bad, good, 1), encoding="utf-8")
    print("Applied v0.36.1: Warding Candle no longer inherits CandleBlock.LIT callback")
elif text.count(good) != 1:
    raise RuntimeError("Unexpected Warding Candle registration; refusing silent patch")

props = root / "gradle.properties"
settings = props.read_text(encoding="utf-8")
previous = "mod_version=1.5.0-restored.36"
next_version = "mod_version=1.5.0-restored.36.1"
if next_version in settings:
    pass
elif settings.count(previous) == 1:
    props.write_text(settings.replace(previous, next_version, 1), encoding="utf-8")
else:
    raise RuntimeError("Unexpected v0.36 mod_version; refusing to rename artifact")
print("Expected runtime-fix release: 1.5.0-restored.36.1")
