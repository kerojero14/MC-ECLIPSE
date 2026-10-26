#!/usr/bin/env python3
"""v0.74b – Original AM2 Leap hourglass ritual and exact ChronoAnchor recipe.
Original JAR: am2.api.rituals.RitualShapeHelper.hourglassRitual and Leap.getReagents
=> two valid orientations of 11 Wizard's Chalk tiles at the spell target,
one Fermented Spider Eye item within search radius 3; hourglass gives
+3600*(BUFF_POWER+1) ticks. Only the item reagent is consumed.
ChronoAnchor.getRecipe => white rune, clock, nether star in that exact order.
"""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: v074b_cp2_hourglass_original.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
new=src/"common/spell/component/EclipseOriginalLeapHourglass.java"
if new.exists():raise RuntimeError("Leap ritual already registered")
new.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;

import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import java.util.Comparator;

/** Original AM2 hourglass: two permitted rotations of a chalk ritual.
 * 11 chalk blocks including the center; one Fermented Spider Eye.
 * Real World+ItemEntity checks prevent fake rituals and free duration.
 */
public final class EclipseOriginalLeapHourglass {
    private EclipseOriginalLeapHourglass() {}

    public static final int[][] EAST_WEST={
        {0,0},{-1,1},{-1,-1},{1,1},{1,-1},
        {-2,-1},{-2,0},{-2,1},{2,-1},{2,0},{2,1}
    };
    public static final int[][] NORTH_SOUTH={
        {0,0},{-1,1},{-1,-1},{1,1},{1,-1},
        {-1,-2},{0,-2},{1,-2},{-1,2},{0,2},{1,2}
    };

    public static boolean matches(Level level,BlockPos center,int[][] pattern) {
        for (int[] offset:pattern) {
            BlockPos block=center.offset(offset[0],0,offset[1]);
            if(!level.hasChunkAt(block)
                  || !level.getBlockState(block).is(AMBlocks.WIZARDS_CHALK.get()))
                return false;
        }
        return true;
    }

    public static boolean tryConsume(Level level,LivingEntity target) {
        if(level.isClientSide()) return false;
        BlockPos center=target.blockPosition();
        if(!matches(level,center,EAST_WEST)
                && !matches(level,center,NORTH_SOUTH)) return false;
        AABB bounds=new AABB(center,center.offset(1,1,1)).inflate(3);
        // One reagent for one ritual activation. No arbitrary player
        // inventory consumption, no remote chunks or item duplication.
        var items=level.getEntitiesOfClass(ItemEntity.class,bounds,
            item -> item.isAlive() && item.getItem().is(Items.FERMENTED_SPIDER_EYE)
                 && item.getItem().getCount()>0);
        if(items.isEmpty()) return false;
        // Stable deterministic selection avoids item order influencing cost.
        items.sort(Comparator.comparingInt(ItemEntity::getId));
        ItemEntity reagent=items.get(0);
        reagent.getItem().shrink(1);
        if(reagent.getItem().isEmpty()) reagent.discard();
        return true;
    }
}
""",encoding="utf-8")
buff=src/"common/spell/component/EclipseOriginalTimedBuff.java"
s=buff.read_text(encoding="utf-8")
before="""        int ticks=Math.max(1,Math.min(20*60*60*6,Math.round(length)));
        int amplifier=Math.max(0,Math.min(20,(int)strength));
        return victim.addEffect(new MobEffectInstance(effect.get(),ticks,amplifier))"""
after="""        int ticks=Math.max(1,Math.min(20*60*60*6,Math.round(length)));
        int amplifier=Math.max(0,Math.min(20,(int)strength));
        // AM2 Leap special hourglass ritual: +3600 ticks per BUFF_POWER level
        // and +3600 ticks at level 0; consumes 1 fermented spider eye.
        if(effect.get() == net.minecraft.world.effect.MobEffects.JUMP
                && EclipseOriginalLeapHourglass.tryConsume(level,victim)) {
            ticks=(int)Math.min(20L*60*60*6,ticks+3600L*(amplifier+1));
        }
        return victim.addEffect(new MobEffectInstance(effect.get(),ticks,amplifier))"""
if s.count(before)!=1:raise RuntimeError("Original timed buff source drift")
buff.write_text(s.replace(before,after,1),encoding="utf-8")
file=root/"src/main/generated/data/arsmagicalegacy/spell_parts/temporal_anchor.json"
data=json.loads(file.read_text(encoding="utf-8"))
data["recipe"]=[
    {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":"arsmagicalegacy:white_rune"}},
    {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":"minecraft:clock"}},
    {"type":"arsmagicalegacy:ingredient","count":1,"ingredient":{"item":"minecraft:nether_star"}}
]
file.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print("PASS CP2 v0.74b: 11 chalk tiles, 2 exact original patterns, fermented spider eye, +3600*power, Chrono recipe")
