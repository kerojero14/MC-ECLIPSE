#!/usr/bin/env python3
import json,runpy,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v081d_cp3_power.py arsmagica-upstream")
root=Path(sys.argv[1]);src=runpy.run_path(str(Path(__file__).with_name("v081d_cp3_power_recipes.py")),run_name="specs")
assert len(src["SPECS"])==7
for name,(_,items) in src["SPECS"].items():
    obj=json.loads((root/"src/main/generated/data/arsmagicalegacy/spell_parts"/(name+".json")).read_text())
    assert obj["recipe"]==[src["step"](v) for v in items],name
    assert sum(x.startswith("etherium:") for x in items)==1
java=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP3HistoricalPowerRecipeGameTests.java").read_text()
assert java.count('@GameTest(template="empty"')==7
print("PASS v0.81d seven full historical Etherium shape recipe arrays and GameTest definitions")
