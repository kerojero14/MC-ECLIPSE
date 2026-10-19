#!/usr/bin/env python3
"""Static source/resource regression checks for original AM2 shape restoration.

The original Java 1.10.2 bytecode is not redistributed. Expected constants
were verified using javap against ArsMagica2-1.10.2-1.5.1-19.jar.
"""
from pathlib import Path
import json
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 arsmagica-fixes/test_v037_original_spell_shapes.py upstream")
root = Path(sys.argv[1])
src = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
chain = (src / "common/spell/shape/Chain.java").read_text(encoding="utf-8")
stats = (src / "common/spell/SpellPartStats.java").read_text(encoding="utf-8")
assert "SpellPartStats.PROCS" in chain and re.search(r"\\bPROCS,", stats), "Original proc modifier stat missing"
assert "helper.trace(caster, level, 8, true," in chain, "Original initial ray reach must be 8 blocks"
assert "getModifiedStat(8, SpellPartStats.RANGE" in chain, "Original jump radius default must be 8"
assert "getModifiedStat(3, SpellPartStats.PROCS" in chain, "Original 3-target proc budget missing"
assert re.search(r"boolean isContinuous\\(\\)\\s*\\{\\s*return false;", chain), "Chain must cast instantly"
assert "visited.add(initial)" in chain, "Initial hit must never be revisited"
assert "visited.addAll(Arrays.asList(ignore))" in chain, "Caster must be excluded"
assert "candidate instanceof LivingEntity living" in chain and "!living.isAlive()" in chain
assert "candidate.distanceToSqr(previous)" in chain
assert "result.add(nearest)" in chain and "visited.add(nearest)" in chain
assert "getEntities(initial, range, 2, ignore)" in chain, "Original default = initial + 2 jumps"
assert "temp.getType()" not in chain, "Nonoriginal same-mob-type bias still present"

costs = {"chain": 1.5, "channel": 1.0, "projectile": 1.25, "rune": 1.8, "wave": 3.0, "zone": 4.5}
for shape, value in costs.items():
    p = root / f"src/main/generated/data/arsmagicalegacy/spell_parts/{shape}.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["manaCost"] == value, f"{shape} mana multiplier should be {value}, got {data['manaCost']}"
assert "mod_version=1.5.0-restored.37" in (root / "gradle.properties").read_text(encoding="utf-8")
print("PASS v0.37: original Chain mode/reach/targets/procs; six old mana shape multipliers")
