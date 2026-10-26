#!/usr/bin/env python3
"""CP4 v0.86: overflow-safe Etherium transactions and Obelisk capability lifecycle.

Do not change AM2 energy costs. Harden malformed/large datapack fuel values
and ensure a removed Obelisk invalidates both Forge LazyOptionals. The
historical source's int overflow can make a full provider appear empty.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v086_cp4_overflow_and_obelisk.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def edit(name,old,new):
    file=base/name
    src=file.read_text(encoding="utf-8")
    if src.count(old)!=1:
        raise RuntimeError("CP4 v0.86 source drift "+name+" count="+str(src.count(old)))
    file.write_text(src.replace(old,new,1),encoding="utf-8")
simple="common/etherium/SimpleEtheriumProvider.java"
edit(simple,
"""    public void add(int value) {
        set(etheriumValue + value);
    }""",
"""    public void add(int value) {
        // Generation must not subtract energy for negative fuel data or
        // wrap Integer.MAX_VALUE into a negative balance.
        if(value<=0)return;
        long result=(long)etheriumValue+(long)value;
        set((int)Math.min((long)maxValue,result));
    }""")
edit(simple,
"""    public boolean canStore(int additional) {
        return etheriumValue + additional <= maxValue;
    }""",
"""    public boolean canStore(int additional) {
        return additional>=0
            && (long)etheriumValue+(long)additional <= (long)maxValue;
    }""")
obelisk="common/block/obelisk/ObeliskBlockEntity.java"
path=base/obelisk
src=path.read_text(encoding="utf-8")
if "void invalidateCaps()" in src:raise RuntimeError("Obelisk capability invalidation already implemented")
marker="""    @NotNull
    @Override
    public <T> LazyOptional<T> getCapability("""
hook="""    /** A broken/unloaded Obelisk must not leave stale energy or item handles. */
    @Override
    public void invalidateCaps() {
        super.invalidateCaps();
        etheriumProviderHolder.invalidate();
        inventoryHolder.invalidate();
    }

"""
if src.count(marker)!=1:raise RuntimeError("Obelisk getCapability position changed")
src=src.replace(marker,hook+marker,1)
anchor="etheriumProvider.canStore(perTick * burnTime)"
if src.count(anchor)!=1:raise RuntimeError("Obelisk fuel accounting expression changed")
src=src.replace(anchor,
 """((long)perTick * (long)burnTime <= Integer.MAX_VALUE
                        && etheriumProvider.canStore(perTick * burnTime))""",1)
path.write_text(src,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.85")!=1:
    raise RuntimeError("CP4 overflow patch requires v0.85")
props.write_text(s.replace("mod_version=1.5.0-restored.85","mod_version=1.5.0-restored.86"),encoding="utf-8")
print("PASS CP4 v0.86 long-arithmetic Etherium safety, negative-fuel rejection, Obelisk capability invalidation")
