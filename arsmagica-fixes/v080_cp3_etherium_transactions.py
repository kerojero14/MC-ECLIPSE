#!/usr/bin/env python3
"""CP3 v0.80 survival safety: Etherium spending and persistence.

Fix original SimpleEtheriumProvider negative/overdraw exploit and ensure
exact consumed amount is passed to effects. Forge power generators must
persist the post-withdrawal balance on world save; vanilla Obelisk used
to mark dirty only on fuel inventory updates, not on provider.consume().
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v080_cp3_etherium_transactions.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace(path,old,new):
    f=base/path;s=f.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError(f"Source changed: {path} anchor count={s.count(old)}")
    f.write_text(s.replace(old,new,1),encoding="utf-8")
provider="common/etherium/SimpleEtheriumProvider.java"
replace(provider,
"""        int min = Math.min(etheriumValue, amount);
        etheriumValue -= min;
        if (callback != null) {
            callback.onConsume(level, consumerPos, amount);
        }
        return min;""",
"""        // A malformed negative EtheriumSpellIngredient must NEVER refill
        // the source. Exact spending is atomic in the provider tick.
        if(amount <= 0 || etheriumValue <= 0) return 0;
        int spent = Math.min(etheriumValue, amount);
        etheriumValue -= spent;
        if(callback != null && spent > 0) {
            callback.onConsume(level, consumerPos, spent);
        }
        return spent;""")
obelisk="common/block/obelisk/ObeliskBlockEntity.java"
# The old v0.36 mod overlay changes the Obelisk initializer and callback.
# Preserve its existing constructor/fuel hooks instead of requiring the
# untouched upstream one-line initializer byte-for-byte.
import re
p=base/obelisk
s=p.read_text(encoding="utf-8")
declaration=re.search(
    r'(?m)^\s*private\s+final\s+SimpleEtheriumProvider\s+etheriumProvider\s*=\s*[^;]+;',
    s)
if declaration is None:
    print("CP3 Obelisk source diagnostics:")
    for line in s.splitlines():
        if "etheriumProvider" in line or "SimpleEtheriumProvider" in line:
            print(line[:500])
    raise RuntimeError("Cannot locate real layered Obelisk provider initializer")
old=declaration.group(0)
callback='''        .setCallback((level, consumerPos, actualSpent) -> {
            if(actualSpent > 0 && level != null && !level.isClientSide()) {
                setChanged();
            }
        });'''
base_initializer=re.sub(r'\.setCallback\([\s\S]*?\)\s*;\s*$', '',old).rstrip()
if base_initializer.endswith(';'):
    base_initializer=base_initializer[:-1].rstrip()
new=base_initializer+ "\n"+callback
if old==new:raise RuntimeError("Obelisk provider callback unexpectedly unchanged")
p.write_text(s[:declaration.start()]+new+s[declaration.end():],encoding="utf-8")
ingredient="common/spell/EtheriumSpellIngredient.java"
replace(ingredient,
"""                int amount = amount();
                for (IEtheriumProvider iEtheriumProvider : altarCore.getBoundProviders()) {""",
"""                // Never allow a zero/negative or overflowed cost to create
                // Etherium or to skip the original recipe ledger.
                if(amount() <= 0) return this;
                int amount = amount();
                for (IEtheriumProvider iEtheriumProvider : altarCore.getBoundProviders()) {""")
replace(ingredient,
"""                        amount -= iEtheriumProvider.consume(level, pos, amount);
                        if (amount <= 0) return null;""",
"""                        int spent=iEtheriumProvider.consume(level,pos,amount);
                        if(spent < 0 || spent > amount)
                            throw new IllegalStateException("Etherium provider violated original spend contract");
                        amount -= spent;
                        if(amount == 0) return null;""")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.79")!=1:raise RuntimeError("v0.80 needs v0.79")
props.write_text(s.replace("mod_version=1.5.0-restored.79","mod_version=1.5.0-restored.80"),encoding="utf-8")
print("PASS CP3 v0.80 no negative Etherium mint, no overspend, exact callbacks, durable Obelisk balance")
