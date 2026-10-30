#!/usr/bin/env python3
"""CP14 v2.68 – fix Astral Barrier CLIENT status synchronization and
add lightweight, client-only animated ring rune particles.

CP12 active field is transient and not persisted, correctly resets
after a server restart. But the 1.20.1 BE default update packet
did not send active to the client, meaning CP14 v263 ward status could
not ever show ACTIVE and auras could not react.

Fix by writing a transient "cp14AstralActive" boolean in getUpdateTag
only. load() sets it if present, otherwise defaults false for DISK
loads. This creates no persistent free-power state. Ring particles
are only spawned on clients when the server last confirmed active,
focus nonempty and the user toggled auraVisible via existing menu.
No server-side particle network spam and no extra block/entity IDs.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v268_cp14_astral_active_sync_and_aura_particles.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(path,a,b):
 file=src/path;s=file.read_text(encoding="utf-8")
 if s.count(a)!=1:raise RuntimeError("CP14 v2.68 anchor drift "+path+": "+repr(a[:95]))
 file.write_text(s.replace(a,b,1),encoding="utf-8")
patch("common/block/astral/EclipseAstralBarrierBlock.java",
 '''        return level.isClientSide()?null:createTickerHelper(type,
            AMBlockEntities.ASTRAL_BARRIER.get(),
            EclipseAstralBarrierBlockEntity::serverTick);''',
 '''        return level.isClientSide()
            ?createTickerHelper(type,AMBlockEntities.ASTRAL_BARRIER.get(),
                EclipseAstralBarrierBlockEntity::clientTick)
            :createTickerHelper(type,AMBlockEntities.ASTRAL_BARRIER.get(),
                EclipseAstralBarrierBlockEntity::serverTick);''')
patch("common/block/astral/EclipseAstralBarrierBlockEntity.java",
 '''        active=false;lastPowerScan=-1L;powerSources.clear();''',
 '''        // Disk save never carries active. Packet-only update may do so;
        // without it the client HUD and aura must display INACTIVE.
        active=tag.getBoolean("cp14AstralActive");
        lastPowerScan=-1L;powerSources.clear();''')
patch("common/block/astral/EclipseAstralBarrierBlockEntity.java",
 '''    @Override public CompoundTag getUpdateTag(){return saveWithoutMetadata();}''',
 '''    @Override public CompoundTag getUpdateTag(){
        CompoundTag packet=saveWithoutMetadata();
        // Transient visual-only synchronized flag; intentionally absent
        // from saveAdditional() so a restart never creates free power.
        packet.putBoolean("cp14AstralActive",active);
        return packet;
    }''')
patch("common/block/astral/EclipseAstralBarrierBlockEntity.java",
 '''    @Override protected void saveAdditional(CompoundTag tag){''',
 '''    /** Animated perimeter of the actual server-confirmed focus radius.
     * All particles are CLIENT ONLY, and at most eight per 10 ticks
     * while aura is explicitly enabled. No chunkloading.
     */
    public static void clientTick(Level level,BlockPos pos,BlockState state,
                                  EclipseAstralBarrierBlockEntity barrier){
        if(!level.isClientSide()||!barrier.auraVisible()||!barrier.active())
            return;
        long tick=level.getGameTime();
        if(Math.floorMod(tick+pos.hashCode(),10L)!=0L)return;
        double radius=barrier.radius();
        if(radius<=0||radius>15)return;
        for(int i=0;i<8;i++){
            double angle=(tick*0.0125d)+i*(Math.PI/4d);
            double x=pos.getX()+0.5d+Math.cos(angle)*radius;
            double z=pos.getZ()+0.5d+Math.sin(angle)*radius;
            // Guardian-like pulse: particles drift gently upward.
            double y=pos.getY()+0.7d+0.25d*Math.sin(angle*2d);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.ENCHANT,
                              x,y,z,0.0d,0.03d,0.0d);
        }
    }
    @Override protected void saveAdditional(CompoundTag tag){''')
# The GUI v2.63 now sees real active status, rather than a local default.
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.267")!=1:
 raise RuntimeError("CP14 v2.68 after v2.67")
props.write_text(v.replace("mod_version=1.5.0-restored.267",
                           "mod_version=1.5.0-restored.268"),encoding="utf-8")
print("CP14 v2.68: client Astral active flag synced without persistence and animated aura radius particles; SOURCE ONLY")
