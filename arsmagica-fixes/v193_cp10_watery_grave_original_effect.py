#!/usr/bin/env python3
"""CP10 v1.93 – original Water Elemental Watery Grave, not invented Slowness.
Original EntityAIWaterElementalAttack applies BuffEffectWateryGrave(100,1)
with its 20-tick melee knockback cooldown. The modern port ALREADY
registers AMMobEffects.WATERY_GRAVE; reuse it, do not add a second effect.
Historical BuffEffectWateryGrave.applyEffect/stopEffect are NO-OPs:
the real attack's knockback and effect icon are what the old sources support.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v193_cp10_watery_grave_original_effect.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/entity/EclipseOriginalElemental.java"
s=p.read_text(encoding="utf-8")
def replace(before,after):
    global s
    if s.count(before)!=1:raise RuntimeError("CP10 v1.93 source anchor changed "+repr(before[:140]))
    s=s.replace(before,after,1)
replace("import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMAttributes;",
"""import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMAttributes;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects;""")
replace("""            // Historical WateryGrave has its own CP11 effect; use
            // movement slow as a clearly labelled temporary effect.
            target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN,100,1));""",
"""            // Actual historical status (already registered in AMMobEffects).
            // Unlike the temporary slow used in CP10 v1.86, the 1.7.x
            // original BuffEffectWateryGrave has no tick-time slow effect.
            target.addEffect(new MobEffectInstance(
                AMMobEffects.WATERY_GRAVE.get(),100,1));""")
p.write_text(s,encoding="utf-8")
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP10CreatureGameTests.java"
s=p.read_text(encoding="utf-8")
before="""        if(!target.hasEffect(MobEffects.MOVEMENT_SLOWDOWN)
            ||!target.hurtMarked){"""
after="""        if(!target.hasEffect(com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects.WATERY_GRAVE.get())
            ||!target.hurtMarked){"""
if s.count(before)!=1:raise RuntimeError("CP10 water GameTest anchor drift")
p.write_text(s.replace(before,after,1),encoding="utf-8")
props=root/"gradle.properties";t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.192")!=1:raise RuntimeError("CP10 v1.93 requires v1.92")
props.write_text(t.replace("mod_version=1.5.0-restored.192","mod_version=1.5.0-restored.193"),encoding="utf-8")
print("CP10 v1.93 uses existing original Watery Grave effect; removed invented Slowness; GameTest expectation corrected (not run)")
