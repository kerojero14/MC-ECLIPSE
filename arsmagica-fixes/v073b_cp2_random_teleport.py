#!/usr/bin/env python3
"""CP2 v0.73b: Random Teleport follows original AM2 range (base 9),
Forge cancelable teleport events, plus collision/chunk/worldborder safety.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v073b_cp2_random_teleport.py arsmagica-upstream")
root=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=root/"common/spell/component/RandomTeleport.java"
src=p.read_text(encoding="utf-8")
before="""        float range = ArsMagicaAPI.get().getSpellHelper().getModifiedStat(5, SpellPartStats.RANGE, modifiers, spell, caster, target, index) * 4;
        Entity entity = target.getEntity();
        boolean validPosition;
        Vec3 vec;
        int i = 0;
        do {
            if (i == 100) return SpellCastResult.EFFECT_FAILED;
            vec = new Vec3(entity.getX() + level.getRandom().nextDouble() * range - range / 2f, entity.getY() + level.getRandom().nextDouble() * range - range / 2f, entity.getZ() + level.getRandom().nextDouble() * range - range / 2f);
            BlockPos pos = BlockPos.containing(vec);
            validPosition = level.getBlockState(pos).isAir() && level.getBlockState(pos.below()).canOcclude();
            i++;
        } while (!validPosition);
        entity.moveTo(vec);
        return SpellCastResult.SUCCESS;"""
after="""        // Original 1.10.2 RandomTeleport uses a 9-block base RANGE modifier.
        float range = ArsMagicaAPI.get().getSpellHelper().getModifiedStat(
                9, SpellPartStats.RANGE, modifiers, spell, caster, target, index);
        if (!Float.isFinite(range) || range < 0.1f) return SpellCastResult.EFFECT_FAILED;
        Entity entity = target.getEntity();
        if (level.isClientSide()) return SpellCastResult.SUCCESS;
        for (int i=0;i<100;i++) {
            double x=entity.getX()+(level.getRandom().nextDouble()-0.5d)*range;
            double y=entity.getY()+(level.getRandom().nextDouble()-0.5d)*range;
            double z=entity.getZ()+(level.getRandom().nextDouble()-0.5d)*range;
            if (!safeTeleportTarget(level,entity,x,y,z)) continue;
            // 1.10.2 fires a cancelable EnderTeleportEvent. The 1.20.1
            // Forge equivalent is EntityTeleportEvent.EnderEntity.
            if (entity instanceof LivingEntity living) {
                var event=new net.minecraftforge.event.entity.EntityTeleportEvent.EnderEntity(living,x,y,z);
                if (net.minecraftforge.common.MinecraftForge.EVENT_BUS.post(event)) return SpellCastResult.EFFECT_FAILED;
                x=event.getTargetX();y=event.getTargetY();z=event.getTargetZ();
                if(!safeTeleportTarget(level,entity,x,y,z)) return SpellCastResult.EFFECT_FAILED;
            }
            if(entity instanceof net.minecraft.server.level.ServerPlayer player) {
                player.connection.teleport(x,y,z,player.getYRot(),player.getXRot());
            } else {
                entity.teleportTo(x,y,z);
            }
            entity.fallDistance=0;
            return SpellCastResult.SUCCESS;
        }
        return SpellCastResult.EFFECT_FAILED;"""
if src.count(before)!=1:raise RuntimeError("RandomTeleport upstream source drift "+str(src.count(before)))
src=src.replace(before,after,1)
anchor="""    @Override
    public SpellCastResult invoke(ISpell spell, LivingEntity caster, @Nullable Entity directEntity, Level level, List<ISpellModifier> modifiers, BlockHitResult target, int index, int ticksUsed) {"""
helper="""    /** Validate before AND after the Forge teleport event can adjust the destination. */
    public static boolean safeTeleportTarget(Level level,Entity entity,double x,double y,double z) {
        if (!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z)) return false;
        var pos=BlockPos.containing(x,y,z);
        if (pos.getY()<level.getMinBuildHeight() ||
                y+entity.getBbHeight()>level.getMaxBuildHeight()-1
                || !level.getWorldBorder().isWithinBounds(pos)
                || !level.hasChunkAt(pos) || !level.hasChunkAt(pos.below())
                || !level.hasChunkAt(pos.above())) return false;
        if (level.getFluidState(pos).is(net.minecraft.tags.FluidTags.LAVA)
                || level.getFluidState(pos.above()).is(net.minecraft.tags.FluidTags.LAVA)) return false;
        // Don't teleport into the void, a wall, another unloaded chunk,
        // or a spot where a player's full bounding box suffocates.
        if (level.getBlockState(pos.below()).getCollisionShape(level,pos.below()).isEmpty())
            return false;
        var moved=entity.getBoundingBox().move(x-entity.getX(),y-entity.getY(),z-entity.getZ());
        return level.noCollision(entity,moved);
    }

"""+anchor
if src.count(anchor)!=1:raise RuntimeError("RandomTeleport missing second invoke anchor")
p.write_text(src.replace(anchor,helper,1),encoding="utf-8")
print("PASS CP2 v0.73b original RandomTeleport range and cancelable Forge 1.20.1 event with safe positions")
