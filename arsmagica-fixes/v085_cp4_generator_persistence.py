#!/usr/bin/env python3
"""CP4 v0.85 – real saved-Etherium persistence for original generators.

Original upstream BlackAurem and CelestialPrism only called provider.add()
without marking the block entity dirty. Their static onConsume callbacks
were TODO placeholders, so stored balances could revert on chunk reload.
Obelisk already has a v0.80 callback; do not undo/replace it.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v085_cp4_generator_persistence.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def change(p,old,new):
    if p.count(old)!=1:raise RuntimeError("CP4 generator source drift "+str(path)+" marker count "+str(p.count(old)))
    return p.replace(old,new,1)
for cl,instance,produced in (
    ("blackaurem/BlackAuremBlockEntity.java","etheriumHandler","provider.add(c);"),
    ("celestialprism/CelestialPrismBlockEntity.java","etheriumHolder","provider.add(1);")
):
    path=base/"common/block"/cl
    src=path.read_text(encoding="utf-8")
    old=(".setCallback(BlackAuremBlockEntity::onConsume)" if "blackaurem" in cl
        else ".setCallback(CelestialPrismBlockEntity::onConsume)")
    callback=""".setCallback((level, consumerPos, actualSpent) -> {
        // This BlockEntity must save the post-withdrawal value even when
        // there is no mob damage, fuel, or celestial tick later.
        if(actualSpent>0 && level!=null && !level.isClientSide())setChanged();
    })"""
    src=change(src,old,callback)
    src=change(src,produced,produced+"\n                    setChanged();")
    anchor="    @NotNull\n    @Override\n    public <T> LazyOptional<T> getCapability("
    hook="""    /** An unloaded/destroyed node must not expose a stale energy capability. */
    @Override public void invalidateCaps(){
        super.invalidateCaps();
        """+instance+""".invalidate();
    }

"""
    if "void invalidateCaps()" in src:raise RuntimeError("Node already overrides invalidateCaps")
    src=change(src,anchor,hook+anchor)
    path.write_text(src,encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.84")!=1:
    raise RuntimeError("CP4 generator persistence requires v0.84")
props.write_text(s.replace("mod_version=1.5.0-restored.84","mod_version=1.5.0-restored.85"),encoding="utf-8")
print("PASS CP4 v0.85 Black Aurem and Celestial Prism: mark dirty on actual energy addition/spending, invalidate stale node capabilities")
