#!/usr/bin/env python3
"""CP12 v2.42 - repair the removed pre-1.20 Forge EnderTeleportEvent
API in the Astral Barrier. Forge 47 / 1.20.1 uses:
  net.minecraftforge.event.entity.EntityTeleportEvent.EnderPearl
  net.minecraftforge.event.entity.EntityTeleportEvent.EnderEntity
Both extend EntityTeleportEvent and expose getTargetX/Y/Z.
Actual JavaDocs for Forge 47.1.0/47.2.17 confirmed signatures.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v242_cp12_astral_teleport_forge_1201_api.py upstream")
root=Path(sys.argv[1])
file=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/block/astral/EclipseAstralBarrierTeleportEvents.java"
s=file.read_text(encoding="utf-8")
old="import net.minecraftforge.event.entity.living.EnderTeleportEvent;"
new="import net.minecraftforge.event.entity.EntityTeleportEvent;"
if s.count(old)!=1:raise RuntimeError("Forge Astral teleport import drift")
s=s.replace(old,new,1)
old="""    @SubscribeEvent public static void onEnderTeleport(EnderTeleportEvent event){
        LivingEntity entity=event.getEntityLiving();
        if(!(entity.level() instanceof ServerLevel server))return;"""
new="""    /** Forge 47 has separate cancelable EnderPearl and EnderEntity
     * events; a legacy EnderTeleportEvent class no longer exists.
     */
    @SubscribeEvent public static void onEnderPearl(EntityTeleportEvent.EnderPearl event){
        onEnderTeleport(event,event.getPlayer());
    }
    @SubscribeEvent public static void onEnderEntity(EntityTeleportEvent.EnderEntity event){
        onEnderTeleport(event,event.getEntityLiving());
    }
    private static void onEnderTeleport(EntityTeleportEvent event,LivingEntity entity){
        if(!(entity.level() instanceof ServerLevel server))return;"""
if s.count(old)!=1:raise RuntimeError("Forge Astral event handler drift")
s=s.replace(old,new,1)
if "import net.minecraftforge.event.entity.living.EnderTeleportEvent;" in s:
 raise RuntimeError("Obsolete 1.11 EnderTeleportEvent import survives v2.42")
if s.count("event.setCanceled(true);")!=1:
 raise RuntimeError("Teleport cancel lost or doubled")
file.write_text(s,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.241")!=1:
 raise RuntimeError("CP12 v2.42 follows v2.41")
props.write_text(s.replace("mod_version=1.5.0-restored.241",
                           "mod_version=1.5.0-restored.242"),encoding="utf-8")
print("CP12 v2.42 AstralBarrier uses actual Forge 1.20.1 EnderPearl/EnderEntity events; uncompiled")
