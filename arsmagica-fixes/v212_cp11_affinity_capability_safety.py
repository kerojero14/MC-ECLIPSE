#!/usr/bin/env python3
"""CP11 v2.12 – remove fragile reflection on Forge CapabilityProvider.valid.

TickHandler originally inspected a private field on Forge capability
implementation by reflection every tick, even though modern Forge
has getCapability/isPresent. In a 40+ modpack field mapping changes
could prevent ALL 32 affinities from ticking or crash class load.
Use native capability API instead. Also fix ResourceLocation identity
comparison in affinity shift, and avoid redundant lock sync packets.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v212_cp11_affinity_capability_safety.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace(rel,old,new,label):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP11 v2.12 drift "+label+" "+str(s.count(old)))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
replace("common/handler/TickHandler.java",
"""    private static final Field CAP_PROVIDER_VALID = ObfuscationReflectionHelper.findField(CapabilityProvider.class, "valid");

""",
"""    // No reflective Forge internal field access: the player capability
    // provider's public LazyOptional is the supported readiness test.

""","forge reflection static")
replace("common/handler/TickHandler.java",
"""        try {
            if (!(boolean) CAP_PROVIDER_VALID.get(player)) return;
        } catch (IllegalAccessException ignored) {
            return;
        }""",
"""        if(!player.getCapability(
            com.github.minecraftschurlimods.arsmagicalegacy.common.affinity.AffinityHelper.getCapability()
           ).isPresent())return;""","reflective access replace")
p=src/"common/handler/TickHandler.java";s=p.read_text(encoding="utf-8")
for old in ("import java.lang.reflect.Field;\n",
            "import net.minecraftforge.common.capabilities.CapabilityProvider;\n",
            "import net.minecraftforge.fml.util.ObfuscationReflectionHelper;\n"):
 if s.count(old)!=1:raise RuntimeError("CP11 v2.12 import drift "+old)
 s=s.replace(old,"",1)
p.write_text(s,encoding="utf-8")
replace("common/affinity/AffinityHelper.java",
"""        if (affinity.getId() == Affinity.NONE) return;""",
"""        // ResourceLocation is a value, not an interned enum constant.
        if (affinity.getId().equals(Affinity.NONE)) return;""","none comparison reference equality")
replace("common/affinity/AffinityHelper.java",
"""            unlock(player);
            if (player instanceof ServerPlayer sp) {
                syncToPlayer(sp);
            }
        });
    }

    /**
     * Called on player death""",
"""            // lock/unlock now sync when their state actually changes.
            // Avoid broadcasting duplicate packets on every updateLock.
            unlock(player);
        });
    }

    /**
     * Called on player death""","duplicate lock packets")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.211")!=1:raise RuntimeError("CP11 v2.12 requires v2.11")
props.write_text(s.replace("mod_version=1.5.0-restored.211","mod_version=1.5.0-restored.212"),encoding="utf-8")
print("CP11 v2.12 true Forge capability readiness, no reflection, correct Affinity.NONE equality, no duplicate lock sync (unbuilt)")
