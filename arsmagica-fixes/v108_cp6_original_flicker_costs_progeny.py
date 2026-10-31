#!/usr/bin/env python3
"""CP6 v1.08 – 13 original Flicker operation energy values + Progeny semantics.

Source: user's ArsMagica2-1.10.2-1.5.1-19.jar, javap -c -p
  FlickerOperator{ItemTransport,Light,Containment,Butchery,FelledOak,
  Fishing,FlatLands,GentleRains,MoonstoneAttractor,NaturesBounty,
  PackedEarth,Progeny}. Interdiction inherits Containment.
These values are PowerPerOperation(), not estimated tick costs.
The existing habitat's first three modes are NOT silently rerouted
by this patch; we provide verified reference values in a shared Java
method and correct the ten extra operators actually dispatched here.
Original Progeny sets two compatible adult animals IN LOVE, letting
vanilla finish breeding. It does NOT spawn a free baby in this tick.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v108_cp6_original_flicker_costs_progeny.py arsmagica-upstream")
root=Path(sys.argv[1])
path=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/flicker/EclipseFlickerExtraOperators.java"
s=path.read_text(encoding="utf-8")
def exact(a,b):
    global s
    count=s.count(a)
    if count!=1:
        raise RuntimeError(f"CP6 v1.08 expected one source anchor ({count}) {a[:105]!r}")
    s=s.replace(a,b,1)

exact("""    private EclipseFlickerExtraOperators() {}

    public static boolean tick(Level level, BlockPos origin, int mode) {""",
"""    private EclipseFlickerExtraOperators() {}

    /** Original 1.10.2 operator PowerPerOperation (not a fabricated fee).
     * Interdiction extends Containment and inherits its power cost.
     * Modes 0..2 are reference values for the original habitat handlers.
     */
    public static int originalOperationCost(int mode){
        return switch(mode){
            case 0 -> 10;    // ItemTransport
            case 1 -> 0;     // Light
            case 2 -> 5;     // Interdiction -> Containment
            case 3 -> 500;   // Butchery
            case 4 -> 5;     // Containment
            case 5 -> 100;   // FelledOak
            case 6 -> 500;   // Fishing
            case 7 -> 10;    // FlatLands
            case 8 -> 0;     // GentleRains
            case 9 -> 10;    // MoonstoneAttractor
            case 10 -> 5;    // NaturesBounty
            case 11 -> 10;   // PackedEarth
            case 12 -> 500;  // Progeny
            default -> -1;
        };
    }

    public static boolean tick(Level level, BlockPos origin, int mode) {""")
exact("return EtheriumNetwork.take(level, origin, cost) == cost;",
      "return cost==0 || (cost>0 && EtheriumNetwork.take(level, origin, cost)==cost);")
for old,new in [
    ("if (!energy(level,origin,15))", "if (!energy(level,origin,originalOperationCost(3)))"),
    ("energy(level, origin, 7)", "energy(level, origin, originalOperationCost(4))"),
    ("energy(level, origin, 12)", "energy(level, origin, originalOperationCost(5))"),
    ("if (!energy(level,origin,24))", "if (!energy(level,origin,originalOperationCost(6)))"),
    ("energy(level, origin, 16)", "energy(level, origin, originalOperationCost(7))"),
    ("energy(level, origin, 5)", "energy(level, origin, originalOperationCost(8))"),
    ("energy(level, origin, 4)", "energy(level, origin, originalOperationCost(8))"),
    ("energy(level, origin, 4)", "energy(level, origin, originalOperationCost(9))"),
    ("energy(level, origin, 12)", "energy(level, origin, originalOperationCost(10))"),
    ("energy(level,origin,8)", "energy(level,origin,originalOperationCost(11))"),
]:
    expected=2 if (old=="energy(level, origin, 12)" and "originalOperationCost(5)" in new) or (old=="energy(level, origin, 4)" and "originalOperationCost(8)" in new) else 1
    if s.count(old)!=expected:raise RuntimeError("v1.08 source-call drift "+old+" count="+str(s.count(old))+" expected="+str(expected))
    s=s.replace(old,new,1)

start="    private static boolean progeny(ServerLevel level, BlockPos origin) {"
if s.count(start)!=1:raise RuntimeError("CP6 old Progeny not unique")
i=s.index(start)
end=s.rfind("\n}")
if end<=i:raise RuntimeError("Expected final Progeny method before class end")
replacement="""    /** Original FlickerOperatorProgeny.DoOperation marks TWO compatible
     * adults in-love; vanilla breeding AI produces the baby later.
     * Historical radius=8, 2000 ticks, 500 Etherium/operation.
     * Only loaded chunks and a bounded local animal set are considered.
     */
    private static boolean progeny(ServerLevel level, BlockPos origin) {
        if(level.getGameTime()%2000!=0)return false;
        List<Animal> animals=level.getEntitiesOfClass(Animal.class,
                new AABB(origin).inflate(8),
                a->a.isAlive() && !a.isBaby() && !a.isInLove()
                    && a.getAge()==0
                    && level.hasChunkAt(a.blockPosition()));
        if(animals.size()<2 || animals.size()>=12)return false;
        for(int i=0;i<animals.size();i++){
            Animal a=animals.get(i);
            for(int j=i+1;j<animals.size();j++){
                Animal b=animals.get(j);
                if(a.getClass()!=b.getClass() || !b.isAlive())continue;
                // canMate() in modern Minecraft requires BOTH parents
                // to already be in love: checking it before setInLove()
                // made the old v0.55 operator permanently inert.
                if(!energy(level,origin,originalOperationCost(12)))
                    return false;
                a.setInLove(null);
                b.setInLove(null);
                return true; // vanilla handles offspring and cooldowns
            }
        }
        return false;
    }
"""
s=s[:i]+replacement+s[end:]
if "spawnChildFromBreeding" in s:raise RuntimeError("Old free baby operation survived")
path.write_text(s,encoding="utf-8")
version=root/"gradle.properties"
t=version.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.107")!=1:
    raise RuntimeError("CP6 v1.08 must follow CP5 v1.07")
version.write_text(t.replace("mod_version=1.5.0-restored.107",
                             "mod_version=1.5.0-restored.108"),encoding="utf-8")
print("PASS CP6 v1.08 original operator power prices and 2000t Progeny in-love operation; no free direct baby spawn")
