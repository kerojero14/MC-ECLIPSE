#!/usr/bin/env python3
"""CP6 v1.30: original per-operator Affinity masks and 2 historically
verified special effects:
 - ICE boosts Containment radius by +1 for each adjacent jar.
 - WATER gives Nature's Bounty the Gentle Rains operation on top of growth.
Reference: original AM2 FlickerOperatorContainment.calculateRadius,
FlickerOperatorNaturesBounty.DoOperation, thirteen getMask() methods.
The operator masks are also exposed for GUI/test inspection.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v130_cp6_affinity_masks_and_effects.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
src=base/"common/block/flicker"
rules=src/"EclipseFlickerAffinityRules.java"
if rules.exists():raise RuntimeError("CP6 v1.30 refuses duplicate rules")
rules.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.flicker;

import java.util.Collection;
import java.util.List;

/** The thirteen getMask() arrays decompiled from the 1.10.2 AM2 Jar.
 * Masks are display/color hints, not restrictions on all possible
 * adjacency upgrades (e.g. Lightning modifies Fishing's cadence
 * although Fishing.getMask excludes Lightning).
 */
public final class EclipseFlickerAffinityRules {
    private EclipseFlickerAffinityRules(){}
    private static final List<List<String>> MASKS=List.of(
        List.of("air"),                              // 0 ItemTransport
        List.of("fire","lightning"),                 // 1 Light
        List.of("air","arcane"),                     // 2 Interdiction
        List.of("fire","life"),                      // 3 Butchery
        List.of("air","ender"),                      // 4 Containment
        List.of("nature","lightning"),               // 5 Felled Oak
        List.of("water","nature"),                  // 6 Fishing
        List.of("earth","ice"),                     // 7 Flat Lands
        List.of("water"),                            // 8 Gentle Rains
        List.of("lightning","arcane","earth"),      // 9 Moonstone Attractor
        List.of("nature","water","life"),          // 10 Nature's Bounty
        List.of("earth"),                            // 11 Packed Earth
        List.of("life")                              // 12 Progeny
    );
    public static List<String> mask(int mode){
        return mode>=0 && mode<MASKS.size()?MASKS.get(mode):List.of();
    }
    public static int count(Collection<String> upgrades,String affinity){
        if(upgrades==null || affinity==null)return 0;
        int n=0;
        for(String value:upgrades)if(affinity.equals(value))n++;
        return Math.min(n,6); // six direct Habitat neighbors maximum
    }
    public static int containmentRadius(Collection<String> upgrades){
        // Original Containment base radius six, +1 per Ice upgrade.
        return 6+count(upgrades,"ice");
    }
    public static int itemTransportBatch(Collection<String> upgrades){
        // Original DoOperation counts +32 per ARCANE jar, minimum 1.
        return 1+32*count(upgrades,"arcane");
    }
}
""",encoding="utf-8")
extra=src/"EclipseFlickerExtraOperators.java";s=extra.read_text(encoding="utf-8")
def patch(a,b):
    global s
    if s.count(a)!=1:raise RuntimeError("v1.30 source drift in operators "+repr(a[:100]))
    s=s.replace(a,b,1)
patch("""    public static boolean tick(Level level, BlockPos origin, int mode) {
        if (!(level instanceof ServerLevel server)) return false;""",
"""    public static boolean tick(Level level, BlockPos origin, int mode) {
        return tick(level,origin,mode,java.util.List.of());
    }
    /** Server-only original Focus execution with six nearby captured-Jar
     * affinity upgrades. Keep the historical three-arg API for GameTests.
     */
    public static boolean tick(Level level, BlockPos origin,int mode,
                               java.util.Collection<String> upgrades){
        if (!(level instanceof ServerLevel server)) return false;""")
patch("case 4 -> containment(server, origin);",
      "case 4 -> containment(server, origin, upgrades);")
patch("case 10 -> naturesBounty(server, origin);",
      "case 10 -> naturesBountyWithWater(server, origin, upgrades);")
patch("    private static boolean containment(ServerLevel level, BlockPos origin) {",
"""    private static boolean containment(ServerLevel level, BlockPos origin,
                                        java.util.Collection<String> upgrades) {""")
patch("""new AABB(origin).inflate(7), Entity::isAlive);""",
"""new AABB(origin).inflate(
                   EclipseFlickerAffinityRules.containmentRadius(upgrades)), Entity::isAlive);""")
patch("    private static boolean naturesBounty(ServerLevel level, BlockPos origin) {",
"""    /** In original NaturesBounty.DoOperation, each WATER upgrade triggers
     * FlickerOperatorGentleRains.DoOperation. Rains has 0 Etherium cost.
     */
    private static boolean naturesBountyWithWater(ServerLevel level,BlockPos origin,
                                                   java.util.Collection<String> upgrades){
        boolean wet=false;
        if(EclipseFlickerAffinityRules.count(upgrades,"water")>0)
            wet=gentleRains(level,origin);
        return naturesBounty(level,origin) || wet;
    }

    private static boolean naturesBounty(ServerLevel level, BlockPos origin) {""")
extra.write_text(s,encoding="utf-8")
hab=src/"FlickerHabitatBlockEntity.java"
s=hab.read_text(encoding="utf-8")
old="EclipseFlickerExtraOperators.tick(level, pos, block.operatorMode)"
new="EclipseFlickerExtraOperators.tick(level, pos, block.operatorMode, block.getNeighborUpgradeAffinities())"
if s.count(old)!=1:raise RuntimeError("CP6 v1.30 habitat operator dispatch changed")
hab.write_text(s.replace(old,new,1),encoding="utf-8")
# Real captured affinities should be available in Creative for mod testing
# without changing Survival capture/crafting mechanics.
events=base/"common/handler/EventHandler.java"
s=events.read_text(encoding="utf-8")
old="""            if (!AMItems.HIDDEN_ITEMS.contains(o)) {
                output.accept(item);
            }"""
new="""            if(item instanceof com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem){
                output.accept(item);
                for(String affinity:
                    com.github.minecraftschurlimods.arsmagicalegacy.common.entity.flicker.EclipseFlickerAffinity.NAMES)
                    output.accept(com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem.filled(item,affinity));
                continue;
            }
            if (!AMItems.HIDDEN_ITEMS.contains(o)) {
                output.accept(item);
            }"""
if s.count(old)!=1:raise RuntimeError("CP6 v1.30 Creative tab source changed")
events.write_text(s.replace(old,new,1),encoding="utf-8")
# Fix Java 1.20.1 LivingEntity.causeFallDamage API (returns boolean).
entity=base/"common/entity/flicker/EclipseFlickerEntity.java"
s=entity.read_text(encoding="utf-8")
old="""    @Override public void causeFallDamage(float distance,float multiplier,
                                         DamageSource damageSource){}"""
new="""    @Override public boolean causeFallDamage(float distance,float multiplier,
                                            DamageSource damageSource){return false;}"""
if s.count(old)!=1:raise RuntimeError("CP6 v1.30 expected v1.28 fall damage method")
entity.write_text(s.replace(old,new,1),encoding="utf-8")
p=root/"gradle.properties";v=p.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.129")!=1:raise RuntimeError("v1.30 requires v1.29")
p.write_text(v.replace("mod_version=1.5.0-restored.129",
    "mod_version=1.5.0-restored.130"),encoding="utf-8")
print("CP6 v130: all 13 original affinity display masks, ICE radius, WATER bounty rain, ARCANE batch specification, Creative Jar variants, correct 1.20.1 fall damage signature")
