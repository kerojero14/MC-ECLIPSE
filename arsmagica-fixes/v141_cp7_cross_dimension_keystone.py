#!/usr/bin/env python3
"""CP7 v1.41: server-global persistent Keystone route directory and safe
cross-dimension PLAYER teleports with validated landing.

The original 1.10.2 registers portal coordinates and dimension ID in a
global list; this Forge port uses Overworld SavedData so other dimensions
are addressable after restart. Only loaded active matching destination
receptacles with a complete 5x5 frame can be used; never force-loads
chunks. Same-level LivingEntities still traverse; cross-dimensional
travel is restricted to real ServerPlayer until other Entity movers are
explicitly tested. No untrusted client-defined target coordinates.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v141_cp7_cross_dimension_keystone.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/keystone"
registry=base/"EclipseKeystoneGatewayRoutes.java"
if registry.exists():raise RuntimeError("CP7 v141 route SavedData collision")
registry.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone;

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
import java.util.List;

/** Bounded server-global active Gateway directory, persisted in overworld.
 * The directory never by itself authorizes traversal. Each candidate is
 * reverified against the actually LOADED destination BlockEntity and frame.
 */
public final class EclipseKeystoneGatewayRoutes extends SavedData {
    private static final String SAVE_ID="arsmagicalegacy_keystone_global_routes";
    private static final int MAX=4096;
    private final List<Destination> nodes=new ArrayList<>();

    public record Destination(ResourceKey<Level> dimension,BlockPos position,long code) {
        public String identity(){
            return dimension.location().toString()+"|"+position.asLong();
        }
    }
    public EclipseKeystoneGatewayRoutes(){}
    public static EclipseKeystoneGatewayRoutes load(CompoundTag nbt){
        EclipseKeystoneGatewayRoutes data=new EclipseKeystoneGatewayRoutes();
        ListTag list=nbt.getList("routes",Tag.TAG_COMPOUND);
        for(int i=0;i<Math.min(list.size(),MAX);i++){
            CompoundTag rec=list.getCompound(i);
            ResourceLocation dim=ResourceLocation.tryParse(rec.getString("dimension"));
            if(dim==null || !rec.contains("pos",Tag.TAG_LONG))continue;
            ResourceKey<Level> level=ResourceKey.create(Registries.DIMENSION,dim);
            BlockPos pos=BlockPos.of(rec.getLong("pos"));
            if(data.nodes.stream().noneMatch(e->e.dimension().equals(level)
                      && e.position().equals(pos)))
                data.nodes.add(new Destination(level,pos,rec.getLong("code")));
        }
        return data;
    }
    @Override public CompoundTag save(CompoundTag nbt){
        ListTag list=new ListTag();
        for(Destination route:nodes){
            CompoundTag entry=new CompoundTag();
            entry.putString("dimension",route.dimension().location().toString());
            entry.putLong("pos",route.position().asLong());
            entry.putLong("code",route.code());
            list.add(entry);
        }
        nbt.put("routes",list);
        return nbt;
    }
    public static EclipseKeystoneGatewayRoutes at(MinecraftServer server){
        return server.overworld().getDataStorage().computeIfAbsent(
            EclipseKeystoneGatewayRoutes::load,
            EclipseKeystoneGatewayRoutes::new,SAVE_ID);
    }
    public void register(ServerLevel world,BlockPos pos,long code){
        ResourceKey<Level> dimension=world.dimension();
        for(int i=0;i<nodes.size();i++){
            Destination old=nodes.get(i);
            if(old.dimension().equals(dimension) && old.position().equals(pos)){
                if(old.code()!=code){nodes.set(i,new Destination(dimension,pos.immutable(),code));setDirty();}
                return;
            }
        }
        if(nodes.size()>=MAX)return; // bounded directory, fail closed
        nodes.add(new Destination(dimension,pos.immutable(),code));
        setDirty();
    }
    public void unregister(ServerLevel world,BlockPos pos){
        if(nodes.removeIf(e->e.dimension().equals(world.dimension())
                             && e.position().equals(pos)))setDirty();
    }
    /** Next eligible GLOBAL gateway in stable order (original 'next gate'
     * contract). No new chunk ever gets loaded while resolving routes.
     */
    public Destination next(ServerLevel from,BlockPos pos,long code){
        if(nodes.isEmpty())return null;
        List<Destination> ordered=nodes.stream()
            .sorted(Comparator.comparing(Destination::identity)).toList();
        String current=from.dimension().location()+"|"+pos.asLong();
        int start=0;
        for(int i=0;i<ordered.size();i++){
            if(ordered.get(i).identity().equals(current)){start=(i+1)%ordered.size();break;}
        }
        for(int n=0;n<ordered.size();n++){
            Destination dest=ordered.get((start+n)%ordered.size());
            if(dest.dimension().equals(from.dimension()) && dest.position().equals(pos))
                continue;
            if(dest.code()!=code)continue;
            ServerLevel target=from.getServer().getLevel(dest.dimension());
            if(target==null || !target.hasChunkAt(dest.position()))continue;
            if(!(target.getBlockEntity(dest.position()) instanceof
                 EclipseKeystoneReceptacleBlockEntity other))continue;
            if(!other.isActive() || other.getRouteCode()!=code ||
               !EclipseKeystoneReceptacleBlockEntity.validFrame(target,dest.position()))
                continue;
            return dest;
        }
        return null;
    }
}
""",encoding="utf-8")
be=base/"EclipseKeystoneReceptacleBlockEntity.java"
s=be.read_text(encoding="utf-8")
def patch(old,new):
    global s
    if s.count(old)!=1:raise RuntimeError("CP7 v141 source drift "+repr(old[:110]))
    s=s.replace(old,new,1)
patch("    public boolean isActive(){return active;}",
"""    public boolean isActive(){return active;}
    /** Server-side route match; not client-controlled. */
    public long getRouteCode(){return code;}
    @Override public void onLoad(){
        super.onLoad();
        if(active && level instanceof ServerLevel server)
            EclipseKeystoneGatewayRoutes.at(server.getServer())
                .register(server,worldPosition,code);
    }
    @Override public void setRemoved(){
        if(level instanceof ServerLevel server)
            EclipseKeystoneGatewayRoutes.at(server.getServer())
                .unregister(server,worldPosition);
        super.setRemoved();
    }""")
patch("    public void deactivate(){active=false;setChanged();}",
"""    public void deactivate(){
        active=false;
        if(level instanceof ServerLevel server)
            EclipseKeystoneGatewayRoutes.at(server.getServer())
                .unregister(server,worldPosition);
        setChanged();
    }""")
patch("""        code=key;
        active=true;""",
"""        code=key;
        active=true;
        EclipseKeystoneGatewayRoutes.at(level.getServer()).register(level,worldPosition,code);""")
old=r"""        BlockPos destination=findDestination(level,pos,gate.code);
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
new=r"""        var dest=EclipseKeystoneGatewayRoutes.at(level.getServer())
              .next(level,pos,gate.code);
        if(dest==null)return;
        ServerLevel target=level.getServer().getLevel(dest.dimension());
        if(target==null || !target.hasChunkAt(dest.position()) ||
           !(target.getBlockEntity(dest.position()) instanceof
                EclipseKeystoneReceptacleBlockEntity other) ||
           !other.active || other.code!=gate.code)return;
        LivingEntity entity=occupants.get(0);
        // Only actual players can traverse between dimensions. Other
        // living mobs keep the original same-dimension teleport behavior,
        // avoiding undocumented ITeleporter or unsafe Nether portal scaling.
        if(target!=level && !(entity instanceof
                 net.minecraft.server.level.ServerPlayer))return;
        if(entity instanceof net.minecraft.world.entity.player.Player player &&
           (!gate.canPlayerAccess(player) || !other.canPlayerAccess(player)))return;
        Vec3 exit=new Vec3(dest.position().getX()+.5d,
                dest.position().getY()-3d,dest.position().getZ()+.5d);
        if(exit.y<target.getMinBuildHeight()+1 ||
           exit.y>=target.getMaxBuildHeight()-2)return;
        // Authoritative landing safety in destination world, not source.
        // Includes collision with existing blocks, no forced chunks.
        if(!target.noCollision(entity,
               entity.getBoundingBox().move(exit.subtract(entity.position()))))return;
        if(EtheriumNetwork.take(level,pos,TELEPORT_ETHERIUM)!=TELEPORT_ETHERIUM)
            return;
        gate.cooldown=80;
        other.cooldown=80;
        if(target==level){
            entity.teleportTo(exit.x,exit.y,exit.z);
        }else if(entity instanceof net.minecraft.server.level.ServerPlayer player){
            player.teleportTo(target,exit.x,exit.y,exit.z,
                              player.getYRot(),player.getXRot());
        }
        // Both entries are immediately unregistered. No portal loops
        // and no stale active state after successful cross-level transfer.
        gate.deactivate();
        other.deactivate();"""
patch(old,new)
# Remove unused 32-block finder to make the runtime route contract
# auditable. The signature is private, never called externally.
start=s.find("    private static BlockPos findDestination(ServerLevel level,BlockPos origin,long code){")
if start<0:raise RuntimeError("CP7 v141 legacy destination finder drift")
end=s.find("\n    }",start)
if end<0:raise RuntimeError("CP7 v141 legacy finder close drift")
s=s[:start]+s[end+6:]
be.write_text(s,encoding="utf-8")
props=root/"gradle.properties";p=props.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.140")!=1:raise RuntimeError("v141 must follow v140")
props.write_text(p.replace("mod_version=1.5.0-restored.140",
                           "mod_version=1.5.0-restored.141"),encoding="utf-8")
print("CP7 v1.41: global persisted dimension-ID portal index, deterministic next active matching gate, loaded-chunk-only landing, player cross-dim teleport, server authorization and immediate index cleanup")
