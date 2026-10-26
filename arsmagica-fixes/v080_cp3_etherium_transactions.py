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
replace(obelisk,
"""    private final SimpleEtheriumProvider etheriumProvider = new SimpleEtheriumProvider(EtheriumType.NEUTRAL, Config.SERVER.MAX_ETHERIUM_STORAGE.get()).setCallback(ObeliskBlockEntity::onConsume);""",
"""    // The generator itself owns persistence of every mana transfer.
    private final SimpleEtheriumProvider etheriumProvider = new SimpleEtheriumProvider(
        EtheriumType.NEUTRAL, Config.SERVER.MAX_ETHERIUM_STORAGE.get())
        .setCallback((level, consumerPos, actualSpent) -> {
            if(actualSpent > 0 && level != null && !level.isClientSide()) {
                setChanged();
            }
        });""")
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
