#!/usr/bin/env python3
"""Regression gates for high-impact AM2 1.10.2 spell behavior restored in v0.38."""
from pathlib import Path
import json
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 arsmagica-fixes/test_v038_spell_behavior.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
shape=src/"common/spell/shape"
def read(path):
    return Path(path).read_text(encoding="utf-8")
part=read(src/"common/init/AMSpellParts.java")
assert 'RUNE_PROCS' in part and 'SpellPartStats.PROCS, DefaultSpellPartStatModifier.COUNTING' in part, "Rune Procs is still inert"
rules={
    "Rune": "needsToComeFirst()",
    "Zone": "needsToComeFirst()",
    "Wall": "needsToComeFirst()",
    "Wave": "needsToComeFirst()",
    "AoE": "isEndShape()",
    "Channel": "isEndShape()",
}
for key, constraint in rules.items():
    s=read(shape/(key+".java"))
    assert constraint in s, f"Missing AM2 original shape constraint: {key} / {constraint}"
for key in ("Chain", "Beam", "Touch", "Self"):
    s=read(shape/(key+".java"))
    assert "public boolean needsToComeFirst() {\n        return false;" in s, "Incorrect first-only restriction: "+key

rune=read(shape/"Rune.java")
for needle in ('helper.trace(caster, level, 8, true,', 'BlockPos pos = blockHit.getBlockPos().above();',
               'SpellPartStats.PROCS', 'rune.setSpell(spell, caster, index, awardXp, triggers)',
               'level.getBlockState(pos).canBeReplaced()', 'Direction.DOWN'):
    assert needle in rune, "Original Rune mechanics missing: "+needle
be=read(src/"common/block/spellrune/SpellRuneBlockEntity.java")
for needle in ('TRIGGERS_KEY', 'remainingTriggers--', 'remainingTriggers <= 0',
               'entity.getUUID().equals(caster.getUUID())', 'setChanged();',
               'public void setSpell(ISpell spell, LivingEntity caster, int index, boolean awardXp, int charges)'):
    assert needle in be, "Rune tile fails original multi-proc functionality: "+needle
assert 'if (spell != null)' in be, "Rune tile NBT may crash before the initial spell is set"

aoe=read(shape/"AoE.java")
for needle in ('java.util.HashSet<>();', 'seen.add(target)',
               'case X -> origin.offset(0, a, b)', 'case Y -> origin.offset(a, 0, b)',
               'case Z -> origin.offset(a, b, 0)', 'applied ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED'):
    assert needle in aoe, "Original 2-D AoE plane or targeting broken: "+needle
assert "for (int y = -rad; y <= radius; y++)" not in aoe, "AoE triple nested duplicate loop returned"
assert "if (appliedToAtLeastOneEntity) return" not in aoe, "AoE prematurely skips block stage"

for key, cost in (("binding",1.0),("toggle",0.7)):
    data=json.loads(read(root/f"src/main/generated/data/arsmagicalegacy/spell_parts/{key}.json"))
    assert data["manaCost"]==cost, "AM2 original mana multiplier changed: "+key

assert "mod_version=1.5.0-restored.38" in read(root/"gradle.properties")
print("PASS AM2 v0.38: rune charges, proc modifier, AoE planes, seven shape constraints, original Binding/Toggle costs")
