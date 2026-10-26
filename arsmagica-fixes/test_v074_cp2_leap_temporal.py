#!/usr/bin/env python3
"""CP2 static checks preserving original bytecode semantics and safety."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v074_cp2_leap_temporal.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
component=(base/"common/spell/component/EclipseOriginalTimedBuff.java").read_text()
anchor=(base/"common/effect/TemporalAnchorEffect.java").read_text()
event=(base/"common/handler/EffectHandler.java").read_text()
parts=(base/"common/init/AMSpellParts.java").read_text()
for marker in ["getModifiedStat(600f,SpellPartStats.DURATION",
               "getModifiedStat(0f,SpellPartStats.POWER",
               "victim.addEffect(new MobEffectInstance(effect.get(),ticks,amplifier))",
               "if(level.isClientSide()) return SpellCastResult.SUCCESS;"]:
    assert marker in component,marker
assert 'JUMP_BOOST     = SPELL_PARTS.register("jump_boost"' in parts
assert 'TEMPORAL_ANCHOR = SPELL_PARTS.register("temporal_anchor"' in parts
for marker in ["public static boolean hasSnapshot", "if (!hasSnapshot(entity))",
               "if(!level.getWorldBorder().isWithinBounds(destination)",
               "player.connection.teleport(x,y,z",
               "outer.remove(\"TemporalAnchor\")",
               "entity.fallDistance=0"]:
    assert marker in anchor,marker
assert 'hasSnapshot(entity)' in event
assert 'event.getAmount()/(float)(power+1)' in event
data=root/"src/main/generated/data/arsmagicalegacy/spell_parts"
leap=json.loads((data/"jump_boost.json").read_text())
chrono=json.loads((data/"temporal_anchor.json").read_text())
assert leap["manaCost"]==70.0 and leap["affinities"]=={"arsmagicalegacy:air":0.01}
assert [x["ingredient"]["item"] for x in leap["recipe"]]==["arsmagicalegacy:white_rune","minecraft:hopper"]
assert chrono["manaCost"]==80.0 and chrono["affinities"]=={"arsmagicalegacy:arcane":0.15}
assert (root/"gradle.properties").read_text().count("mod_version=1.5.0-restored.74")==1
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseOriginalTimedBuffGameTests.java").read_text()
assert tests.count('@GameTest(template="empty"')==4
print("PASS v0.74 CP2 Leap/Chrono 600 ticks, historic 70/80 mana, recipe and four GameTests")
