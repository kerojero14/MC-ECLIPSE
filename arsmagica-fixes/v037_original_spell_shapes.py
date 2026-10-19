#!/usr/bin/env python3
"""AM2 1.10.2 spell shape parity fixes for the Forge 1.20.1 restoration.

Reference: am2.spell.shape.{Chain,Projectile,Rune,Wave,Zone,Channel}
decompiled bytecode of ArsMagica2-1.10.2-1.5.1-19.jar.

This script modifies only the temporary GitHub Actions upstream checkout,
never commits upstream's licensed source files into MC-ECLIPSE.
"""
import json
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 arsmagica-fixes/v037_original_spell_shapes.py arsmagica-upstream")
root = Path(sys.argv[1])
base = root / "src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
chain = base / "common/spell/shape/Chain.java"
stats = base / "common/spell/SpellPartStats.java"
properties = root / "gradle.properties"


def once(text: str, before: str, after: str, target: str) -> str:
    if text.count(before) == 1:
        return text.replace(before, after, 1)
    if after in text:
        return text
    raise RuntimeError(f"v0.37 unexpected/ambiguous source anchor in {target}: {before[:100]!r}")


source = chain.read_text(encoding="utf-8")
source = once(
    source,
    "super(SpellPartStats.RANGE, SpellPartStats.TARGET_NON_SOLID);",
    "super(SpellPartStats.RANGE, SpellPartStats.PROCS, SpellPartStats.TARGET_NON_SOLID);",
    str(chain),
)
source = once(
    source, "helper.trace(caster, level, 16, true,",
    "helper.trace(caster, level, 8, true,", str(chain)
)
source = once(
    source, "helper.getModifiedStat(4, SpellPartStats.RANGE,",
    "helper.getModifiedStat(8, SpellPartStats.RANGE,", str(chain)
)
source = once(
    source,
    "getModifiedStat(8, SpellPartStats.RANGE, modifiers, spell, caster, hit, index), caster))",
    "getModifiedStat(8, SpellPartStats.RANGE, modifiers, spell, caster, hit, index), "
    "Math.max(0, Math.min(31, (int) helper.getModifiedStat(3, SpellPartStats.PROCS, modifiers, spell, caster, hit, index) - 1)), caster))",
    str(chain),
)
source = once(
    source,
    "    public boolean isContinuous() {\n        return true;\n    }",
    "    public boolean isContinuous() {\n        return false;\n    }",
    str(chain),
)
start = source.index("    public static List<Entity> getEntities(Entity initial, double range, Entity... ignore) {")
method_text = source[start:]
depth = 0
begin = method_text.index("{")
end = None
for index in range(begin, len(method_text)):
    if method_text[index] == "{":
        depth += 1
    elif method_text[index] == "}":
        depth -= 1
        if depth == 0:
            end = index + 1
            break
if end is None:
    raise RuntimeError("Cannot determine Chain.getEntities method boundary")
replacement = """    public static List<Entity> getEntities(Entity initial, double range, Entity... ignore) {
        return getEntities(initial, range, 2, ignore);
    }

    /**
     * Original AM2 Chain: three total targets by default, counting the initial hit.
     * Additional jumps use the nearest LIVE target within 8 blocks (RANGE may
     * modify this), never the caster, previous hits or the initial target.
     */
    public static List<Entity> getEntities(Entity initial, double range, int maxAdditional, Entity... ignore) {
        if (initial == null || !Double.isFinite(range) || range <= 0 || maxAdditional <= 0)
            return List.of();
        double boundedRange = Math.min(range, 64.0d);
        double rangeSquared = boundedRange * boundedRange;
        java.util.Set<Entity> visited = new java.util.HashSet<>();
        visited.add(initial);
        visited.addAll(Arrays.asList(ignore));
        List<Entity> result = new ArrayList<>();
        Entity previous = initial;
        for (int jump = 0; jump < Math.min(31, maxAdditional); jump++) {
            Entity nearest = null;
            double nearestDistance = Double.POSITIVE_INFINITY;
            for (Entity candidate : initial.level().getEntities(previous,
                    previous.getBoundingBox().inflate(boundedRange))) {
                if (!(candidate instanceof LivingEntity living) || !living.isAlive() || visited.contains(candidate))
                    continue;
                double distance = candidate.distanceToSqr(previous);
                if (distance > rangeSquared || distance >= nearestDistance)
                    continue;
                nearest = candidate;
                nearestDistance = distance;
            }
            if (nearest == null) break;
            result.add(nearest);
            visited.add(nearest);
            previous = nearest;
        }
        return result;
    }"""
source = source[:start] + replacement + source[start + end:]
chain.write_text(source, encoding="utf-8")

stat_source = stats.read_text(encoding="utf-8")
stat_source = once(stat_source, "    PIERCING,\n    POWER,", "    PIERCING,\n    PROCS,\n    POWER,", str(stats))
stats.write_text(stat_source, encoding="utf-8")

# Original manaCostMultiplier() values as evidenced by AM2 1.10.2 javap.
# Original AoE, Beam, Binding and Toggle require special handling of their
# dynamic/toggle costs and are deliberately NOT changed in this pass.
multipliers = {
    "chain": 1.5,
    "channel": 1.0,
    "projectile": 1.25,
    "rune": 1.8,
    "wave": 3.0,
    "zone": 4.5,
}
spell_data = root / "src/main/generated/data/arsmagicalegacy/spell_parts"
for key, desired in multipliers.items():
    file = spell_data / (key + ".json")
    data = json.loads(file.read_text(encoding="utf-8"))
    original = data.get("manaCost")
    if not isinstance(original, (float, int)):
        raise RuntimeError(f"No numeric mana cost for {file}")
    data["manaCost"] = desired
    file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"AM2-original {key} mana shape multiplier: {original} => {desired}")

prop_source = properties.read_text(encoding="utf-8")
prop_source = once(prop_source, "mod_version=1.5.0-restored.36.1",
                   "mod_version=1.5.0-restored.37", str(properties))
properties.write_text(prop_source, encoding="utf-8")
print("Original Chain casting, targeting and stat PROCS restored (v0.37).")
