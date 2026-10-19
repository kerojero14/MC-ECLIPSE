#!/usr/bin/env python3
"""Build original Minecraft-compatible OGG/Vorbis sound effects for ECLIPSE."""
from __future__ import annotations

import json
import math
import random
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'src' / 'main' / 'resources' / 'assets' / 'eclipse_ores'
SAMPLE_RATE = 24000
PI2 = math.tau
SOUNDS = {
    'case_open': 0.74,
    'reel_tick': 0.105,
    'reel_slow': 0.18,
    'reward': 0.94,
    'legendary_reward': 1.38,
    'mythic_reward': 1.85,
}


def tone(buf: list[float], at: float, length: float, frequency: float, amplitude: float,
         slide: float = 0.0, release: float = 3.2, bright: float = 0.2) -> None:
    """Pluck with finite attack/release, gentle frequency glide and harmonics."""
    start = round(at * SAMPLE_RATE)
    samples = min(round(length * SAMPLE_RATE), len(buf) - start)
    phase = 0.0
    for i in range(max(0, samples)):
        t = i / SAMPLE_RATE
        u = t / max(.001, length)
        f = frequency * (1 + slide * u)
        phase += PI2 * f / SAMPLE_RATE
        env = min(1.0, t / .006) * math.exp(-release * u) * max(0.0, 1 - u) ** .37
        value = (math.sin(phase) + bright * math.sin(2 * phase) + .07 * math.sin(3 * phase)) * env
        buf[start + i] += amplitude * value


def noise(buf: list[float], at: float, length: float, amplitude: float,
          release: float = 7.0, seed: int = 17) -> None:
    rng = random.Random(seed)
    start = round(at * SAMPLE_RATE)
    count = min(round(length * SAMPLE_RATE), len(buf) - start)
    last = 0.0
    for i in range(max(0, count)):
        u = i / max(1, count)
        last = .6 * last + .4 * rng.uniform(-1, 1)
        buf[start + i] += amplitude * last * math.exp(-release * u) * max(0.0, 1 - u)


def make(name: str, duration: float) -> list[float]:
    sound = [0.0] * round(duration * SAMPLE_RATE)
    if name == 'case_open':
        tone(sound, .00, .41, 167, .32, slide=.95, release=1.3, bright=.39)
        tone(sound, .06, .42, 251, .19, slide=-.08, release=3.0)
        tone(sound, .18, .43, 503, .20, slide=.12, release=3.8)
        noise(sound, .00, .34, .23, release=2, seed=111)
        noise(sound, .27, .19, .19, release=5, seed=313)
    elif name == 'reel_tick':
        tone(sound, .00, .084, 1080, .37, slide=-.33, release=2.0, bright=.22)
        tone(sound, .002, .080, 490, .10, slide=-.18, release=4)
        noise(sound, .00, .025, .40, release=9, seed=21)
    elif name == 'reel_slow':
        tone(sound, .00, .155, 680, .35, slide=-.38, release=2.5, bright=.15)
        tone(sound, .015, .120, 274, .15, slide=-.15, release=3)
        noise(sound, .00, .028, .27, release=7, seed=44)
    elif name == 'reward':
        for t, f in ((.0, 523.25), (.15, 659.25), (.29, 783.99), (.45, 1046.5)):
            tone(sound, t, .40, f, .29, release=2.7)
        tone(sound, .48, .40, 261.63, .15, release=2.0)
    elif name == 'legendary_reward':
        for i, f in enumerate((392.0, 493.88, 587.33, 783.99, 987.77, 1174.66)):
            tone(sound, i * .14, .46, f, .31, release=2.0, bright=.28)
        for f in (392, 587.33, 783.99):
            tone(sound, .86, .44, f, .13, release=1.6)
        noise(sound, .77, .37, .09, release=4, seed=59)
    elif name == 'mythic_reward':
        for t, f, a in ((0, 130.81, .22), (.16, 196, .26), (.33, 261.63, .28),
                        (.51, 349.23, .25), (.67, 523.25, .32), (.85, 698.46, .29),
                        (1.03, 1046.5, .31)):
            tone(sound, t, .68, f, a, release=1.8, bright=.20)
        for f in (261.63, 392, 523.25, 1046.5):
            tone(sound, 1.20, .61, f, .18, release=1.35)
        noise(sound, .95, .54, .13, release=4, seed=77)
    else:
        raise ValueError(name)
    delay = round(.065 * SAMPLE_RATE)
    for i in range(delay, len(sound)):
        sound[i] += .105 * sound[i-delay]
    peak = max(max(abs(x) for x in sound), 1e-6)
    gain = min(1.0, .83 / peak)
    for i, val in enumerate(sound):
        fade_in = min(1.0, i / max(1, round(.003 * SAMPLE_RATE)))
        fade_out = min(1.0, (len(sound)-1-i) / max(1, round(.030 * SAMPLE_RATE)))
        sound[i] = max(-1.0, min(1.0, val * gain * fade_in * fade_out))
    return sound


def main() -> None:
    if not shutil.which('ffmpeg'):
        raise SystemExit('ffmpeg is required to encode Minecraft .ogg sounds')
    directory = ASSETS / 'sounds'
    directory.mkdir(parents=True, exist_ok=True)
    for name, duration in SOUNDS.items():
        data = make(name, duration)
        with tempfile.TemporaryDirectory(prefix='eclipse-audio-') as temp:
            pcm = Path(temp) / 'sound.wav'
            with wave.open(str(pcm), 'wb') as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SAMPLE_RATE)
                w.writeframes(struct.pack('<' + 'h'*len(data), *(round(sample*32767) for sample in data)))
            output = directory / f'{name}.ogg'
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(pcm),
                            '-c:a', 'libvorbis', '-qscale:a', '4', str(output)], check=True)
            if not output.is_file() or output.stat().st_size < 200:
                raise ValueError('Failed to render '+str(output))
            print(f'{name}: {duration:.2f}s, {output.stat().st_size} bytes')
    definitions = {
        key: {'subtitle': f'subtitles.eclipse_ores.{key}',
              'sounds': [{'name': 'eclipse_ores:'+key, 'stream': False, 'volume': 1.0}]}
        for key in SOUNDS
    }
    (ASSETS / 'sounds.json').write_text(json.dumps(definitions, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
