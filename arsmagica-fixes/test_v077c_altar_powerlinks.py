#!/usr/bin/env python3
"""No accidental power-source links erased at a chunk boundary."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v077c_altar_powerlinks.py arsmagica-upstream")
base=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/altar"
s=(base/"AltarCoreBlockEntity.java").read_text(encoding="utf-8")
i=s.index("public List<IEtheriumProvider> getBoundProviders()")
j=s.index("public void bindProvider(BlockPos pos)",i)
power=s[i:j];binding=s[j:s.index("@NotNull",j)]
for x in ("level.hasChunkAt(pos) && !helper.hasEtheriumProvider(level,pos)",
          "setChanged();","sync();",".flatMap(opt -> opt.resolve().stream())",
          ".filter(level::hasChunkAt)"):
    assert x in power,x
for x in ("if(changed)","setChanged();","sync();","level.isClientSide()",
          "boundPositions.add(pos)","boundPositions.remove(pos)"):
    assert x in binding,x
assert "orElseThrow(" not in power
print("PASS CP3 no unexpected unlink on unloaded chunk, server-owned persistent bound Etherium sources")
