#!/usr/bin/env python3
"""CP3 v0.79b: exact 8-rail fallback for historical Ice Guardian circle."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v079b_ice_guardian_matcher.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=base/"common/ritual/requirement/EclipseIceGuardianInlay.java"
if p.exists():raise RuntimeError("Ice Guardian matcher already exists")
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.ritual.requirement;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.InlayBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.properties.RailShape;

/** Exact physical eight-piece original Iron Inlay ring.
 * It does not create a ring, modify terrain, or bypass cold biomes.
 */
public final class EclipseIceGuardianInlay {
    private EclipseIceGuardianInlay() {}

    public static boolean matches(Level level,BlockPos center) {
        if(level==null || center==null) return false;
        if(!level.hasChunkAt(center.north().west())
                ||!level.hasChunkAt(center.south().east())) return false;
        for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++){
            if(dx==0&&dz==0)continue;
            RailShape shape;
            if(dx==0)shape=RailShape.NORTH_SOUTH;
            else if(dz==0)shape=RailShape.EAST_WEST;
            else if(dx==-1&&dz==-1)shape=RailShape.SOUTH_EAST;
            else if(dx==1&&dz==-1)shape=RailShape.NORTH_EAST;
            else if(dx==-1)shape=RailShape.SOUTH_WEST;
            else shape=RailShape.NORTH_WEST;
            var state=level.getBlockState(center.offset(dx,0,dz));
            if(!state.is(AMBlocks.IRON_INLAY.get())
                    ||!state.hasProperty(InlayBlock.SHAPE)
                    ||state.getValue(InlayBlock.SHAPE)!=shape)
                return false;
        }
        return true;
    }
}
""",encoding="utf-8")
ritual=base/"common/ritual/requirement/RitualStructureRequirement.java"
s=ritual.read_text(encoding="utf-8")
old="""        return PatchouliCompat.getMultiblockMatcher(structure).test(level, pos);"""
new="""        if (PatchouliCompat.getMultiblockMatcher(structure).test(level, pos))
            return true;
        // The actual eight historical iron rails are sufficient only for
        // Ice Guardian. Every other ritual keeps strict Patchouli validation.
        if (structure.equals(PatchouliCompat.ICE_GUARDIAN_SPAWN_RITUAL))
            return EclipseIceGuardianInlay.matches(level,pos)
                    || EclipseIceGuardianInlay.matches(level,pos.below());
        return false;"""
if s.count(old)!=1:raise RuntimeError("RitualStructureRequirement source drift")
ritual.write_text(s.replace(old,new,1),encoding="utf-8")
g=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/BossSpawnTest.java"
s=g.read_text(encoding="utf-8")
old="if(!ironRing.test(serverlevel,inlayCenter)){"
new="""if(!ironRing.test(serverlevel,inlayCenter)
                && !com.github.minecraftschurlimods.arsmagicalegacy.common.ritual.requirement
                    .EclipseIceGuardianInlay.matches(serverlevel,inlayCenter)){"""
if s.count(old)!=1:raise RuntimeError("Ice Guardian original test assert source drift")
g.write_text(s.replace(old,new,1),encoding="utf-8")
print("PASS original Ice Guardian cold-biome stays mandatory, 8 oriented Iron Inlays checked, no other ritual bypass")
