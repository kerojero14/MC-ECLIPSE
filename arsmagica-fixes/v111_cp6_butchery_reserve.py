#!/usr/bin/env python3
"""CP6 v1.11: prevent Flicker Butchery from counting protected animals as surplus.
Only loaded, eligible adults count towards the two-animal breeding reserve.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v111_cp6_butchery_reserve.py arsmagica-upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker/EclipseFlickerExtraOperators.java"
s=p.read_text(encoding="utf-8")
a="""                a -> a.isAlive() && !a.isBaby());
        for (Animal a : animals) {
            int count = adults.merge(a.getType(),1,Integer::sum);
            if (count<=2) continue;
            // Tamed pets were never intended as an automated food source.
            if (a instanceof net.minecraft.world.entity.TamableAnimal pet && pet.isTame())
                continue;"""
b="""                a -> a.isAlive() && !a.isBaby()
                    && level.hasChunkAt(a.blockPosition())
                    && !(a instanceof net.minecraft.world.entity.TamableAnimal pet && pet.isTame()));
        // Count all eligible adults before choosing a victim. The previous
        // incremental count could kill the third animal while ignoring pets
        // in the reserve and was sensitive to entity iteration order.
        for (Animal a : animals) adults.merge(a.getType(),1,Integer::sum);
        for (Animal a : animals) {
            if (adults.getOrDefault(a.getType(),0)<=2) continue;"""
if s.count(a)!=1: raise RuntimeError("CP6 v1.11 Butchery source drift")
s=s.replace(a,b,1)
p.write_text(s,encoding="utf-8")
v=root/"gradle.properties"
t=v.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.110")!=1:raise RuntimeError("CP6 v1.11 requires v1.10")
v.write_text(t.replace("mod_version=1.5.0-restored.110","mod_version=1.5.0-restored.111"),encoding="utf-8")
print("PASS CP6 v1.11: Butchery preserves two eligible wild adults per species; pets and unloaded entities excluded")
