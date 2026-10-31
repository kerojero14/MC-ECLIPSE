#!/usr/bin/env python3
"""CP10 v1.92: fix natural aquatic Water Elemental survival/AI.
v1.86 introduced IN_WATER spawning in v1.87 but used a common
WaterAvoidingRandomStrollGoal and default Monster oxygen: aquatic
Water Elementals would flee water/drown. Historical Water Elemental
lives and attacks underwater. Separate swim goal + underwater breathing.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v192_cp10_water_elemental_aquatic_ai.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/entity/EclipseOriginalElemental.java"
s=p.read_text(encoding="utf-8")
def replace(before,after):
 global s
 if s.count(before)!=1:raise RuntimeError("CP10 water AI drift "+repr(before[:110]))
 s=s.replace(before,after,1)
replace("import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;",
        "import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;\n"
        "import net.minecraft.world.entity.ai.goal.RandomSwimmingGoal;")
replace("        goalSelector.addGoal(6,new WaterAvoidingRandomStrollGoal(this,.5d));",
"""        // Original Water Elemental is an aquatic hunter, not a
        // WaterAvoidingRandomStrollGoal monster fleeing its ocean biome.
        if(kind==Kind.WATER)
            goalSelector.addGoal(6,new RandomSwimmingGoal(this,.55d,20));
        else
            goalSelector.addGoal(6,new WaterAvoidingRandomStrollGoal(this,.5d));""")
replace("    @Override public void aiStep(){",
"""    @Override public boolean canBreatheUnderwater(){
        return kind==Kind.WATER;
    }
    @Override public void aiStep(){""")
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.191")!=1:raise RuntimeError("CP10 v1.92 follows v1.91")
props.write_text(s.replace("mod_version=1.5.0-restored.191","mod_version=1.5.0-restored.192"),encoding="utf-8")
print("CP10 v1.92 Water Elemental underwater breathing and genuine swimming goal source staged")
