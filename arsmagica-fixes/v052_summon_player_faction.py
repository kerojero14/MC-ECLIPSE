#!/usr/bin/env python3
"""v0.52 CP3: original player-owned summon faction damage and target filtering.

Mithion/ArsMagica2 EntityUtilities.makeSummon_PlayerFaction only assigns
hostile-mob attack targets, never players or peaceful mobs. Preserve that
distinction without changing monster-owned minions or existing save IDs.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2: raise SystemExit("Usage: v052_summon_player_faction.py arsmagica-upstream")
root=Path(sys.argv[1]); base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=base/"common/spell/EclipseOriginalSummonManager.java"
s=p.read_text(encoding="utf-8")
def replace_one(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError(f"v0.52 source anchor mismatch: {old[:110]!r}; found {s.count(old)}")
    s=s.replace(old,new,1)
replace_one('    public static final String OWNER_KEY = "arsmagicalegacy:summon_owner";',
'''    public static final String OWNER_KEY = "arsmagicalegacy:summon_owner";
    public static final String PLAYER_FACTION_KEY = "arsmagicalegacy:summon_player_faction";''')
replace_one('''        mob.getPersistentData().putUUID(OWNER_KEY, caster.getUUID());
        mob.getPersistentData().putLong(EXPIRES_KEY,''',
'''        mob.getPersistentData().putUUID(OWNER_KEY, caster.getUUID());
        mob.getPersistentData().putBoolean(PLAYER_FACTION_KEY,
                caster instanceof net.minecraft.world.entity.player.Player);
        mob.getPersistentData().putLong(EXPIRES_KEY,''')
replace_one('''        if (!(ownerEntity instanceof LivingEntity owner) || !owner.isAlive()) return;
        if (mob.getTarget() == owner ||''',
'''        if (!(ownerEntity instanceof LivingEntity owner) || !owner.isAlive()) return;
        // Preserve player faction for summons persisted before v0.52.
        if (owner instanceof net.minecraft.world.entity.player.Player)
            mob.getPersistentData().putBoolean(PLAYER_FACTION_KEY, true);
        // Original player-aligned Summon targets monsters, not players,
        // farm animals or other neutral mobs.
        if (mob.getPersistentData().getBoolean(PLAYER_FACTION_KEY)
                && mob.getTarget() != null
                && !(mob.getTarget() instanceof Monster))
            mob.setTarget(null);
        if (mob.getTarget() == owner ||''')
replace_one('''    public static void onLivingAttack(LivingAttackEvent event) {
        Entity attacker = event.getSource().getEntity();''',
'''    public static void onLivingAttack(LivingAttackEvent event) {
        Entity attacker = event.getSource().getEntity();
        // Damage is blocked too, not merely AI acquisition, including
        // melee attacks and projectiles fired by an owned skeleton.
        // Monster-owned summons retain their natural aggression.
        if (attacker instanceof Mob summon
                && summon.getPersistentData().hasUUID(OWNER_KEY)
                && summon.getPersistentData().getBoolean(PLAYER_FACTION_KEY)
                && !(event.getEntity() instanceof Monster)) {
            event.setCanceled(true);
            return;
        }''')
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties"
t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.51")!=1:raise RuntimeError("requires v0.51")
props.write_text(t.replace("mod_version=1.5.0-restored.51","mod_version=1.5.0-restored.52"),encoding="utf-8")
print("PASS v0.52 CP3 original player faction acquisition and friendly-fire protection")
