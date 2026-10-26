#!/usr/bin/env python3
"""CP2 v0.74b historical 11-tile hourglass and ordered ChronoAnchor recipe."""
import sys,json
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v074b_hourglass.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
s=(src/"common/spell/component/EclipseOriginalLeapHourglass.java").read_text()
buff=(src/"common/spell/component/EclipseOriginalTimedBuff.java").read_text()
for value in ('{-2,-1}','{2,1}','{1,2}','{-1,-2}',
              'AMBlocks.WIZARDS_CHALK.get()',
              'Items.FERMENTED_SPIDER_EYE',
              'reagent.getItem().shrink(1)',
              'if(level.isClientSide()) return false;',
              'if(!matches(level,center,EAST_WEST)'):
    assert value in s,value
assert 'EclipseOriginalLeapHourglass.tryConsume(level,victim)' in buff
assert 'ticks+3600L*(amplifier+1)' in buff
chrono=json.loads((root/"src/main/generated/data/arsmagicalegacy/spell_parts/temporal_anchor.json").read_text())
assert [i["ingredient"]["item"] for i in chrono["recipe"]]==[
 "arsmagicalegacy:white_rune","minecraft:clock","minecraft:nether_star"]
assert chrono["manaCost"]==80.0
print("PASS v0.74b original hourglass geometry/reagent and original ChronoAnchor altar ordering")
