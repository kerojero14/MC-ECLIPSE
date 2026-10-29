#!/usr/bin/env python3
"""CP9 v1.73 – repair dedicated-server bossbar tracking and historical Life Guardian invulnerability.

Original EntityLifeGuardian: invulnerable while summoned minions live,
can actually be damaged when they are gone, 2 hp heal per 40 ticks. The
1.20.1 upstream had a logic error that made it invulnerable to every
normal source forever. AbstractBoss also showed bars based on a fixed
world origin, recursively re-tracking players. Vanilla entity tracking
startSeenByPlayer/stopSeenByPlayer is the correct server lifecycle.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v173_cp9_bossbar_life_guardian.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(relative,old,new):
 p=src/relative;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP9 v1.73 upstream drift "+relative+": "+repr(old[:110]))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
p=src/"common/entity/AbstractBoss.java";s=p.read_text(encoding="utf-8")
for line in (
    "import com.google.common.collect.Sets;\n",
    "import net.minecraft.server.level.ServerLevel;\n",
    "import net.minecraft.world.entity.EntitySelector;\n",
    "import java.util.HashSet;\n",
    "import java.util.Set;\n",
    "    private int ticksSinceLastPlayerScan = 0;\n"
):
 if s.count(line)!=1:raise RuntimeError("AbstractBoss unexpected import/scan "+line)
 s=s.replace(line,"",1)
old="""        if (!level.isClientSide()) {
            for (ServerPlayer player : ((ServerLevel) level).getPlayers(EntitySelector.ENTITY_STILL_ALIVE.and(EntitySelector.withinDistance(0, 128, 0, 192.0D)))) {
                bossEvent.addPlayer(player);
            }
        }"""
if s.count(old)!=1:raise RuntimeError("Original AbstractBoss constructor player scan drift")
s=s.replace(old,"        // Server entity tracking invokes startSeenByPlayer when a player\n"
             "        // can actually see THIS boss, not world origin (0,128,0).",1)
old="""        if (bossEvent != null) {
            bossEvent.setProgress(getHealth() / getMaxHealth());
            if (!level().isClientSide()) {
                bossEvent.setVisible(isAlive());
                if (ticksSinceLastPlayerScan++ >= 20) {
                    updatePlayers();
                    ticksSinceLastPlayerScan = 0;
                }
            }
        }"""
new="""        if (!level().isClientSide()) {
            bossEvent.setProgress(Math.max(0f,Math.min(1f,
                getHealth()/Math.max(1f,getMaxHealth()))));
            bossEvent.setVisible(isAlive());
        }"""
if s.count(old)!=1:raise RuntimeError("Original AbstractBoss aiStep player scan drift")
s=s.replace(old,new,1)
if s.count("        updatePlayers();\n")!=1:raise RuntimeError("Old kill() call changed")
s=s.replace("        updatePlayers();\n","",1)
a=s.index("    private void updatePlayers() {")
b=s.index("    public enum Action {",a)
s=s[:a]+"""    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        if(isAlive())bossEvent.addPlayer(player);
    }
    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        bossEvent.removePlayer(player);
    }
    @Override
    public void die(DamageSource source) {
        super.die(source);
        bossEvent.setVisible(false);
        bossEvent.removeAllPlayers();
    }

"""+s[b:]
p.write_text(s,encoding="utf-8")

p=src/"common/entity/LifeGuardian.java";s=p.read_text(encoding="utf-8")
old="""        return pSource.is(DamageTypes.FELL_OUT_OF_WORLD) && super.hurt(pSource, pAmount);"""
new="""        // Historically the Life Guardian's minions absorb its defenses:
        // normal damage is blocked WHILE they live, but not forever.
        // Administrative out-of-world damage must remain effective.
        if(!pSource.is(DamageTypes.FELL_OUT_OF_WORLD)
            && minions.stream().anyMatch(e->e!=null && e.isAlive() && !e.isRemoved()))
            return false;
        return super.hurt(pSource,pAmount);"""
if s.count(old)!=1:raise RuntimeError("Life invulnerable upstream condition moved")
s=s.replace(old,new,1)
old="""        if (!level().isClientSide()) {
            minions.removeIf(Objects::isNull);"""
new="""        if (!level().isClientSide()) {
            // Historical self-regeneration occurs every 40 server ticks.
            if(tickCount%40==0 && isAlive() && getHealth()<getMaxHealth())
                heal(2f);
            minions.removeIf(Objects::isNull);"""
if s.count(old)!=1:raise RuntimeError("Life server AI anchor changed")
s=s.replace(old,new,1)
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.172")!=1:raise RuntimeError("v1.73 requires v1.72")
props.write_text(s.replace("mod_version=1.5.0-restored.172","mod_version=1.5.0-restored.173"),encoding="utf-8")
print("CP9 v1.73 fixed Life Guardian permanent invulnerability and global/origin BossBar tracking (source only)")
