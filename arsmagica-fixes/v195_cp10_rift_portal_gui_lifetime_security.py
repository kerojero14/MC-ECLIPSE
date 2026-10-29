#!/usr/bin/env python3
"""CP10 v1.95 – rift access is anchored to the actual portal.
The upstream RiftContainer.stillValid() is always TRUE: with v1.89 a
player could keep the GUI open after the world Rift expired, travelled
64+ blocks away, or changed dimension. Preserve the existing personal
54-slot RiftHolder and standalone Spell:Rift menu; add separate
PortalBoundRiftContainer server-side only when clicked via portal.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v195_cp10_rift_portal_gui_lifetime_security.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/magic/rift/EclipsePortalBoundRiftContainer.java"
if p.exists():raise RuntimeError("CP10 portal container duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.magic.rift;

import com.github.minecraftschurlimods.arsmagicalegacy.common.entity.EclipseRiftStorage;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.items.IItemHandlerModifiable;
import java.util.UUID;

/** The player's own persistent rift items, bound to a temporary portal.
 * When the portal expires, disappears, or is >8 blocks away, server
 * closes the container automatically. Never copy/re-own the inventory.
 */
public final class EclipsePortalBoundRiftContainer implements Container {
    private final RiftContainer delegate;
    private final UUID portalUuid;
    public EclipsePortalBoundRiftContainer(IItemHandlerModifiable handler,
                                          UUID portalUuid) {
        delegate=new RiftContainer(handler);
        this.portalUuid=portalUuid;
    }
    @Override public int getContainerSize(){return delegate.getContainerSize();}
    @Override public boolean isEmpty(){return delegate.isEmpty();}
    @Override public ItemStack getItem(int i){return delegate.getItem(i);}
    @Override public ItemStack removeItem(int i,int n){
        return delegate.removeItem(i,n);
    }
    @Override public ItemStack removeItemNoUpdate(int i){
        return delegate.removeItemNoUpdate(i);
    }
    @Override public void setItem(int i,ItemStack stack){
        delegate.setItem(i,stack);
    }
    @Override public void setChanged(){delegate.setChanged();}
    @Override public void clearContent(){delegate.clearContent();}
    @Override public boolean stillValid(Player player){
        if(!(player.level() instanceof ServerLevel level))return false;
        Entity found=level.getEntity(portalUuid);
        return found instanceof EclipseRiftStorage portal
            && !portal.isRemoved() && portal.isAlive()
            && portal.elapsedTicks()<portal.ticksToLive()
            && player.distanceToSqr(portal)<=64d;
    }
}
""",encoding="utf-8")
p=src/"common/magic/rift/RiftMenu.java"
s=p.read_text(encoding="utf-8")
anchor="""    public static RiftMenu rift(int windowId, Inventory inv, Player player, int size) {
        return new RiftMenu(windowId, inv, new RiftContainer(ArsMagicaAPI.get().getRiftHelper().getRift(player).orElseThrow(() -> new RuntimeException("Could not retrieve rift capability for LivingEntity %s{%s}".formatted(player.getGameProfile().getName(), player.getGameProfile().getId())))), size);
    }"""
replacement=anchor[:-2]+"""

    /** Server-only portal-bound menu; the normal entity-target Rift
     * spell remains accessible without a world portal as upstream. */
    public static RiftMenu riftPortal(int windowId, Inventory inv,
                                      net.minecraft.server.level.ServerPlayer player,
                                      int size,java.util.UUID portalId){
        var handler=ArsMagicaAPI.get().getRiftHelper().getRift(player)
             .orElseThrow(()->new IllegalStateException("Rift capability missing"));
        return new RiftMenu(windowId,inv,
             new EclipsePortalBoundRiftContainer(handler,portalId),size);
    }
}"""
if s.count(anchor)!=1:raise RuntimeError("CP10 RiftMenu expected constructor factory changed")
p.write_text(s.replace(anchor,replacement,1),encoding="utf-8")
p=src/"common/entity/EclipseRiftStorage.java";s=p.read_text(encoding="utf-8")
old="""           (window,inv,user)->RiftMenu.rift(window,inv,sp,rows),"""
new="""           (window,inv,user)->RiftMenu.riftPortal(window,inv,sp,rows,getUUID()),"""
if s.count(old)!=1:raise RuntimeError("CP10 portal RiftMenu invoke changed")
p.write_text(s.replace(old,new,1),encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.194")!=1:raise RuntimeError("CP10 v1.95 follows v1.94")
props.write_text(s.replace("mod_version=1.5.0-restored.194","mod_version=1.5.0-restored.195"),encoding="utf-8")
print("CP10 v1.95 Rift portal GUI now invalidated by distance/dimension/death/expiry, personal inventory unchanged; untested")
