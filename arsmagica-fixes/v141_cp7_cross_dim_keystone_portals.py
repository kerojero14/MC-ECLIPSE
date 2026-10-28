#!/usr/bin/env python3
"""CP7 v1.41 – opt-in cross-dimension gateway registry and safe transfer.

Original AM2: BlocksCommonProxy.getNextKeystonePortalLocation(...,false,..)
only searches the SAME dimension. The true multidimensional=true branch
returns current position. This patch adds the user-requested EXPLICIT
EXTENSION without claiming it is a 1.10.2 original function:
Only ACTIVE gates with the same NONZERO three-rune combination, whose
target chunks are ALREADY loaded, may link across dimensions. Registry
is saved in Overworld SavedData and validates each candidate against a
REAL matching loaded block entity/frame at transfer time.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v141_cp7_cross_dim_keystone_portals.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
index=src/"common/block/keystone/EclipseKeystoneGatewayIndex.java"
if index.exists():raise RuntimeError("CP7 v141 duplicate index")
index.parent.mkdir(parents=True,exist_ok=True)
index.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.saveddata.SavedData;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Persisted registry contains only coordinates and gate-code hints.
 * NOT trusted as authorization: every destination must have a loaded,
 * active, same-code and structurally valid block entity at use time.
 */
public final class EclipseKeystoneGatewayIndex extends SavedData {
    private static final String ID="arsmagicalegacy_cp7_gateway_locations";
    private static final int MAX_ENTRIES=4096;
    private final Map<String,Entry> known=new LinkedHashMap<>();
    public record Entry(ResourceKey<Level> dimension,BlockPos pos,long code){}
    public static EclipseKeystoneGatewayIndex of(MinecraftServer server){
        return server.overworld().getDataStorage().computeIfAbsent(
            EclipseKeystoneGatewayIndex::load,EclipseKeystoneGatewayIndex::new,ID);
    }
    public static EclipseKeystoneGatewayIndex load(CompoundTag nbt){
        EclipseKeystoneGatewayIndex result=new EclipseKeystoneGatewayIndex();
        ListTag entries=nbt.getList("gates",Tag.TAG_COMPOUND);
        for(int i=0;i<Math.min(MAX_ENTRIES,entries.size());i++){
            CompoundTag tag=entries.getCompound(i);
            ResourceLocation id=ResourceLocation.tryParse(tag.getString("dimension"));
            if(id==null || !tag.contains("pos",Tag.TAG_LONG))continue;
            ResourceKey<Level> dim=ResourceKey.create(Registries.DIMENSION,id);
            BlockPos pos=BlockPos.of(tag.getLong("pos"));
            long code=tag.getLong("code");
            if(code<=0)continue;
            result.known.putIfAbsent(key(dim,pos),new Entry(dim,pos,code));
        }
        return result;
    }
    @Override public CompoundTag save(CompoundTag tag){
        ListTag list=new ListTag();
        for(Entry item:known.values()){
            CompoundTag entry=new CompoundTag();
            entry.putString("dimension",item.dimension().location().toString());
            entry.putLong("pos",item.pos().asLong());
            entry.putLong("code",item.code());
            list.add(entry);
        }
        tag.put("gates",list);
        return tag;
    }
    private static String key(ResourceKey<Level> dim,BlockPos pos){
        return dim.location()+"@"+pos.asLong();
    }
    public void register(ServerLevel world,BlockPos pos,long code){
        if(code<=0 || !world.getChunkSource().hasChunk(pos.getX()>>4,pos.getZ()>>4))
            return;
        String id=key(world.dimension(),pos);
        Entry old=known.get(id);
        if(old!=null && old.code()==code)return;
        if(old==null && known.size()>=MAX_ENTRIES){
            // Fail closed when registry is full: never evict valid known
            // locations silently and never spawn/load chunks to resize.
            return;
        }
        known.put(id,new Entry(world.dimension(),pos.immutable(),code));
        setDirty();
    }
    public void remove(ServerLevel world,BlockPos pos){
        if(known.remove(key(world.dimension(),pos))!=null)setDirty();
    }
    public Entry findOtherDimension(ServerLevel source,BlockPos origin,long code){
        if(code<=0)return null;
        MinecraftServer server=source.getServer();
        List<Entry> entries=new ArrayList<>(known.values());
        entries.sort(Comparator.comparing((Entry e)->e.dimension().location().toString())
            .thenComparingLong(e->e.pos().asLong()));
        for(Entry entry:entries){
            if(entry.code()!=code || entry.dimension().equals(source.dimension()))
                continue;
            ServerLevel target=server.getLevel(entry.dimension());
            if(target==null)continue;
            BlockPos pos=entry.pos();
            if(!target.getChunkSource().hasChunk(pos.getX()>>4,pos.getZ()>>4))
                continue;
            if(target.getBlockEntity(pos) instanceof EclipseKeystoneReceptacleBlockEntity gate &&
               gate.isActive() && gate.getPortalCode()==code &&
               EclipseKeystoneReceptacleBlockEntity.validFrame(target,pos))
                return entry;
        }
        return null;
    }
}
""",encoding="utf-8")

be=src/"common/block/keystone/EclipseKeystoneReceptacleBlockEntity.java"
s=be.read_text(encoding="utf-8")
a="    public boolean isActive(){return active;}"
b="""    public boolean isActive(){return active;}
    /** Persisted matching destination code, never used as an access key. */
    public long getPortalCode(){return code;}
"""
if s.count(a)!=1:raise RuntimeError("v141 portal-code getter anchor drift")
s=s.replace(a,b,1)
a="    public void deactivate(){active=false;setChanged();}"
b="""    public void deactivate(){
        active=false;
        if(level instanceof ServerLevel server)
            EclipseKeystoneGatewayIndex.of(server.getServer()).remove(server,worldPosition);
        setChanged();
    }"""
if s.count(a)!=1:raise RuntimeError("v141 gate deactivate anchor drift")
s=s.replace(a,b,1)
a="        setChanged();\n        return true;\n    }\n    /** Original vertical gate layout"
b="""        setChanged();
        EclipseKeystoneGatewayIndex.of(level.getServer()).register(level,worldPosition,code);
        return true;
    }
    /** Original vertical gate layout"""
if s.count(a)!=1:raise RuntimeError("v141 activation persistence anchor drift")
s=s.replace(a,b,1)
a="        if(gate.cooldown>0)gate.cooldown--;\n        if(!gate.active || level.getGameTime()%10!=0)return;"
b="""        if(gate.cooldown>0)gate.cooldown--;
        // Rebuild index when a chunk loads after a server restart.
        if(gate.active && level.getGameTime()%20==0)
            EclipseKeystoneGatewayIndex.of(level.getServer())
                .register(level,pos,gate.code);
        if(!gate.active || level.getGameTime()%10!=0)return;"""
if s.count(a)!=1:raise RuntimeError("v141 loaded-gate registration anchor drift")
s=s.replace(a,b,1)
a="""        BlockPos destination=findDestination(level,pos,gate.code);
        if(destination==null)return;
        if(!(level.getBlockEntity(destination) instanceof EclipseKeystoneReceptacleBlockEntity other)
                || !other.active)return;
        LivingEntity entity=occupants.get(0);
        Vec3 exit=new Vec3(destination.getX()+.5d,destination.getY()-3d,
                destination.getZ()+.5d);
        if(!level.noCollision(entity,entity.getBoundingBox().move(exit.subtract(entity.position()))))
            return;
        if(EtheriumNetwork.take(level,pos,TELEPORT_ETHERIUM)!=TELEPORT_ETHERIUM)
            return;
        gate.cooldown=80;
        other.cooldown=80;
        entity.teleportTo(exit.x,exit.y,exit.z);
        gate.deactivate();
        other.deactivate();"""
b="""        BlockPos destination=findDestination(level,pos,gate.code);
        if(destination!=null){
            // Preserve original same-dimension route semantics.
            if(!(level.getBlockEntity(destination) instanceof EclipseKeystoneReceptacleBlockEntity other)
                    || !other.active)return;
            LivingEntity entity=occupants.get(0);
            // A gate can be route-unlocked but physically rune-locked.
            // Both endpoints must authorize a player in ANY dimension.
            if(entity instanceof net.minecraft.world.entity.player.Player player &&
                (!gate.canPlayerAccess(player) || !other.canPlayerAccess(player)))
                return;
            Vec3 exit=new Vec3(destination.getX()+.5d,destination.getY()-3d,
                    destination.getZ()+.5d);
            if(!level.noCollision(entity,entity.getBoundingBox().move(exit.subtract(entity.position()))))
                return;
            if(EtheriumNetwork.take(level,pos,TELEPORT_ETHERIUM)!=TELEPORT_ETHERIUM)
                return;
            gate.cooldown=80;
            other.cooldown=80;
            entity.teleportTo(exit.x,exit.y,exit.z);
            gate.deactivate();
            other.deactivate();
            return;
        }
        // CP7 NEW (not original 1.10.2): fallback to a deliberately
        // key-matched, already loaded destination in another dimension.
        if(gate.code<=0)return; // unkeyed portals NEVER cross dimensions
        var location=EclipseKeystoneGatewayIndex.of(level.getServer())
            .findOtherDimension(level,pos,gate.code);
        if(location==null)return;
        ServerLevel target=level.getServer().getLevel(location.dimension());
        if(target==null)return;
        BlockPos at=location.pos();
        if(!target.getChunkSource().hasChunk(at.getX()>>4,at.getZ()>>4))
            return;
        if(!(target.getBlockEntity(at) instanceof EclipseKeystoneReceptacleBlockEntity other)
              || !other.active || other.code!=gate.code || !validFrame(target,at))
            return;
        BlockPos feet=at.below(3);
        Vec3 exit=Vec3.atCenterOf(feet);
        if(!target.getChunkSource().hasChunk(feet.getX()>>4,feet.getZ()>>4)
          || !target.getWorldBorder().isWithinBounds(feet)
          || !target.getBlockState(feet).getCollisionShape(target,feet).isEmpty()
          || !target.getBlockState(feet.above()).getCollisionShape(target,feet.above()).isEmpty())
            return;
        LivingEntity passenger=occupants.get(0);
        // Cross-dimensional transitions are limited to real ServerPlayers:
        // vanilla Entity.changeDimension may create unintended Nether
        // portals or move an untested mob before landing validation.
        if(!(passenger instanceof net.minecraft.server.level.ServerPlayer player))
            return;
        if(!gate.canPlayerAccess(player) || !other.canPlayerAccess(player))
            return;
        // Validate the bounding box in the TARGET dimension, not against
        // the caller's current world; abort rather than teleport into walls.
        if(!target.noCollision(passenger,
             passenger.getDimensions(passenger.getPose()).makeBoundingBox(exit)))return;
        if(EtheriumNetwork.take(level,pos,TELEPORT_ETHERIUM)!=TELEPORT_ETHERIUM)
            return;
        gate.cooldown=80;other.cooldown=80;
        // ServerPlayer.teleportTo(ServerLevel, Set<RelativeMovement>, ...)
        // synchronizes dimension, connection and client position. A failed
        // transfer must not mark both endpoints as successfully consumed.
        boolean arrived=player.teleportTo(target,exit.x,exit.y,exit.z,
            java.util.Set.of(),player.getYRot(),player.getXRot());
        if(!arrived)return;
        gate.deactivate();other.deactivate();"""
if s.count(a)!=1:raise RuntimeError("v141 serverTick portal body drift")
s=s.replace(a,b,1)
be.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.140")!=1:
    raise RuntimeError("CP7 v1.41 requires v1.40")
props.write_text(v.replace("mod_version=1.5.0-restored.140",
                           "mod_version=1.5.0-restored.141"),encoding="utf-8")
print("CP7 v1.41: persistent indexed cross-dimensional portal fallback; active code-matched loaded destination, safe target collision and ServerPlayer teleport")
