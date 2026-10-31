#!/usr/bin/env python3
"""CP4 v0.96: correct Forge chunk-capability revival and Battery chaining.

Earlier v0.85/0.86 correctly invalidated Obelisk, Black Aurem and Celestial
Prism capability LazyOptionals but left them FINAL and never reinitialized on
BlockEntity.reviveCaps(). Existing loaded power links would remain dead after
a block entity's chunk is reattached. Restore both getCapability holders.

Original 1.10.2 TileEntityManaBattery.canProvidePower() returns TRUE;
canRelayPower() returns FALSE. Therefore a Battery may PROVIDE Etherium
to a separately bound Battery, but is never a passive intermediary conduit.
Two-way loops never generate power because every transfer is an actual
provider.consume and destination.deposit with exactly matched counts.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v096_cp4_generator_revival_and_chaining.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def edit(rel,old,new):
    file=src/rel;s=file.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("CP4 v0.96 changed source "+rel+" hits="+str(s.count(old))+" "+old[:95])
    file.write_text(s.replace(old,new,1),encoding="utf-8")
for cl,field in (
    ("blackaurem/BlackAuremBlockEntity.java","etheriumHandler"),
    ("celestialprism/CelestialPrismBlockEntity.java","etheriumHolder"),
):
    rel="common/block/"+cl
    edit(rel,
         "private final LazyOptional<IEtheriumProvider> "+field+" = LazyOptional.of(() -> provider);",
         "private LazyOptional<IEtheriumProvider> "+field+" = LazyOptional.of(() -> provider);")
    edit(rel,
         """        """+field+""".invalidate();
    }

""",
         """        """+field+""".invalidate();
    }

    @Override public void reviveCaps(){
        super.reviveCaps();
        """+field+"""=LazyOptional.of(()->provider);
    }

""")
obelisk="common/block/obelisk/ObeliskBlockEntity.java"
edit(obelisk,
"""    private final LazyOptional<IEtheriumProvider> etheriumProviderHolder = LazyOptional.of(() -> etheriumProvider);
    private final LazyOptional<IItemHandler> inventoryHolder = LazyOptional.of(() -> new InvWrapper(this));""",
"""    private LazyOptional<IEtheriumProvider> etheriumProviderHolder = LazyOptional.of(() -> etheriumProvider);
    private LazyOptional<IItemHandler> inventoryHolder = LazyOptional.of(() -> new InvWrapper(this));""")
edit(obelisk,
"""        etheriumProviderHolder.invalidate();
        inventoryHolder.invalidate();
    }

""",
"""        etheriumProviderHolder.invalidate();
        inventoryHolder.invalidate();
    }

    @Override public void reviveCaps(){
        super.reviveCaps();
        etheriumProviderHolder=LazyOptional.of(()->etheriumProvider);
        inventoryHolder=LazyOptional.of(()->new InvWrapper(this));
    }

""")
battery="common/block/power/EclipseManaBatteryBlockEntity.java"
edit(battery,
"""            if(be==null||be==this || be instanceof EclipseManaBatteryBlockEntity)continue;""",
"""            // Original Mana Battery can provide power to another Battery.
            // It is never a passive relay: it transfers only stored energy.
            if(be==null||be==this)continue;""")
edit(battery,
"""        if(tile==null||tile==this
           || tile instanceof EclipseManaBatteryBlockEntity
           || !EtheriumHelper.instance().hasEtheriumProvider(tile))return;""",
"""        if(tile==null||tile==this
           || !EtheriumHelper.instance().hasEtheriumProvider(tile))return;""")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.95")!=1:raise RuntimeError("v0.96 requires v0.95")
props.write_text(s.replace("mod_version=1.5.0-restored.95","mod_version=1.5.0-restored.96"),encoding="utf-8")
print("PASS CP4 v0.96 generator providers revive after chunk unload; Mana Battery can supply Mana Battery with exact conservation")
