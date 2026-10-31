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
# The historical restoration layers can reformat or partly rewrite the
# upstream hurt() method. Match that method structurally, not by an exact
# single-line return; keep any earlier retaliation/damage hooks intact.
import re
hurt_start=re.search(
    r"public\s+boolean\s+hurt\s*\(\s*DamageSource\s+pSource\s*,\s*float\s+pAmount\s*\)\s*\{",
    s)
if hurt_start is None or len(re.findall(
        r"public\s+boolean\s+hurt\s*\(",s))!=1:
    raise RuntimeError("Life Guardian hurt() not uniquely found")
# Find its closing brace without relying on whitespace or indentation.
opening=s.index("{",hurt_start.start())
depth=0
closing=None
for idx in range(opening,len(s)):
    if s[idx]=="{":depth+=1
    elif s[idx]=="}":
        depth-=1
        if depth==0:
            closing=idx
            break
if closing is None:
    raise RuntimeError("Life Guardian hurt() braces unbalanced")
body=s[opening+1:closing]
# Strip the upstream out-of-world-only final return, if still present.
# A plain super.hurt(...) final return may already have been restored.
tail=re.search(r"return\s+([^;]+);\s*$",body)
if tail is None or "super.hurt(" not in tail.group(1):
    raise RuntimeError("Life Guardian hurt() final damage path changed")
if "FELL_OUT_OF_WORLD" in tail.group(1):
    body=body[:tail.start()]+"return super.hurt(pSource,pAmount);"+body[tail.end():]
elif not re.fullmatch(r"super\.hurt\(\s*pSource\s*,\s*pAmount\s*\)",tail.group(1).strip()):
    raise RuntimeError("Life Guardian unexpected final hurt expression "+repr(tail.group(1)))
# Guarantee the original two invariants independently of the formatting
# used by earlier Life Guardian overlays:
#   (1) out-of-world/admin damage bypasses any existing minion guard;
#   (2) living minions protect against ordinary damage.
# Keep existing hook logic and existing minion checks intact. This guard is
# deliberately in the exact canonical shape expected by the v1.82
# minion-save/reload extension, which adds unresolved-UUID protection.
canonical_guard="""        if(!pSource.is(DamageTypes.FELL_OUT_OF_WORLD)
            && minions.stream().anyMatch(e->e!=null && e.isAlive() && !e.isRemoved()))
            return false;"""
if body.count(canonical_guard)>1:
    raise RuntimeError("Life Guardian multiple canonical protection guards")
if canonical_guard not in body:
    # The bypass is before any earlier minion check, which might otherwise
    # deny admin damage due to its different condition syntax.
    guard="""
        // Administrative damage cannot be stopped by an existing minion gate.
        if(pSource.is(DamageTypes.FELL_OUT_OF_WORLD))
            return super.hurt(pSource,pAmount);
        // Summoned living minions protect this boss from ordinary damage.
"""+canonical_guard+"\n"
    body=guard+body
    print("Life Guardian installed canonical minion guard and early void bypass")
else:
    print("Life Guardian canonical minion protection already present")
s=s[:opening+1]+body+s[closing:]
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
