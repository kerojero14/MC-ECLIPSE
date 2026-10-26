#!/usr/bin/env python3
"""Static CP4 v0.87 safety invariants; the Forge GameTests remain runtime gates."""
import json
import sys
from pathlib import Path

if len(sys.argv)!=2:raise SystemExit("Usage: test_v087_cp4_power_integrity.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
battery=(base/"common/block/power/EclipseManaBatteryBlockEntity.java").read_text(encoding="utf-8")
registry=(base/"common/block/power/EclipsePowerNodeRegistry.java").read_text(encoding="utf-8")
wrench=(base/"common/item/CrystalWrenchItem.java").read_text(encoding="utf-8")
tests=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP4PowerIntegrityGameTests.java").read_text(encoding="utf-8")
assert tests.count('@GameTest(template="empty"')==6
for x in ("total>=EclipseManaBatteryBlockEntity.CHARGE_RATE",
          "EclipseManaBatteryBlockEntity.CHARGE_RATE-total",
          "target.equals(battery.getBlockPos())",
          "level.getBlockEntity(target)!=battery"):
    assert x in registry,x
assert "quota.getOrDefault" not in registry
for x in ("!world.hasChunkAt(target)",
          "EclipsePowerNodePathfinder.connected(world,worldPosition,target)",
          "source.distSqr(worldPosition)>32L*32L",
          "links.size()>=128",
          "boolean selected=false;",
          "if(actual>0)selected=true;",
          "void reviveCaps()",
          "output=LazyOptional.of(()->power)",
          "input=LazyOptional.of(()->this)"):
    assert x in battery,x
for x in ("SAVED_DIM_KEY","saved_dimension",
          "context.getLevel().dimension().location().toString()",
          "!context.getLevel().hasChunkAt(savedPos)",
          "helper.hasEtheriumProvider(context.getLevel(),savedPos)",
          "32L*32L",
          ".result().map(Pair::getFirst).orElse(null)"):
    assert x in wrench,x
for lang in ("en_us","de_de"):
    file=root/"src/main/resources/assets/arsmagicalegacy/lang"/(lang+".json")
    obj=json.loads(file.read_text(encoding="utf-8"))
    assert obj["message.arsmagicalegacy.crystal_wrench_dimension"]
assert "mod_version=1.5.0-restored.87" in (root/"gradle.properties").read_text(encoding="utf-8")
print("PASS CP4 v0.87: total 1000/request, no cross-dimension bind, secure position NBT, 32-block wrench, 128 links, safe battery reload, six Forge tests")
