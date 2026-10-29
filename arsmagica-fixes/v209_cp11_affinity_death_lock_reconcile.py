#!/usr/bin/env python3
"""CP11 v2.09 – prevent affinity sync/lock loss and stale permanent buffs.

Fix concrete pre-existing bugs:
- AffinityHolder.onSync only copied depths, not locked flag; death/respawn
  clones lost 100%-affinity locks. lock()/unlock() did not send updates.
- after changing one affinity, v2.02's refresh would rebuild all six
  attributes needlessly, and only runs on changes/login. Reconcile without
  churn every 40 server ticks to tolerate capability/registry reload.
- max health reduction used the MAX depth of both registered abilities
  even if only one corresponding condition currently applied. Use only
  applicable active penalties; remove when conditions lapse.

No duplicate abilities; no mods/blocks altered.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v209_cp11_affinity_death_lock_reconcile.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace(rel,old,new,label):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:
    raise RuntimeError("CP11 v2.09 drift "+label+" count="+str(s.count(old)))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
replace("common/affinity/AffinityHelper.java",
"""    public void lock(Player player) {
        runIfPresent(player, holder -> holder.setLocked(true));
    }

    @Override
    public void unlock(Player player) {
        runIfPresent(player, holder -> holder.setLocked(false));
    }""",
"""    public void lock(Player player) {
        runIfPresent(player, holder -> {
            if(holder.locked())return;
            holder.setLocked(true);
            if(player instanceof ServerPlayer sp)syncToPlayer(sp);
        });
    }

    @Override
    public void unlock(Player player) {
        runIfPresent(player, holder -> {
            if(!holder.locked())return;
            holder.setLocked(false);
            if(player instanceof ServerPlayer sp)syncToPlayer(sp);
        });
    }""","affinity lock network sync")
replace("common/affinity/AffinityHelper.java",
"""        public void onSync(AffinityHolder affinityHolder) {
            depths.clear();
            depths.putAll(affinityHolder.depths());
        }""",
"""        public void onSync(AffinityHolder affinityHolder) {
            if(affinityHolder==this)return;
            depths.clear();
            depths.putAll(affinityHolder.depths());
            // Original locked status MUST survive player death and
            // packet sync. Depths alone cannot express a locked cap.
            locked=affinityHolder.locked();
        }""","affinity holder death clone lock")
replace("common/handler/AbilityHandler.java",
"""        // Each ABI-stable UUID is owned by exactly one affinity modifier.
        if(instance.getModifier(uuid)!=null)instance.removeModifier(uuid);
        Ability ability=manager.get(id);
        if(ability==null||!ability.test(p))return;
        double depth=helper.getAffinityDepthOrElse(p,ability.affinity(),0);
        double min=Objects.requireNonNullElse(ability.bounds().getMin(),0d);
        double amount=depth*scale;
        if(id.equals(AMAbilities.SLOWNESS)||id.equals(AMAbilities.SPEED))
            amount=(depth-min)*scale;
        if(!Double.isFinite(amount)||amount==0)return;
        instance.addTransientModifier(new AttributeModifier(uuid,
            label+" Affinity",amount,op));""",
"""        Ability ability=manager.get(id);
        double amount=0d;
        if(ability!=null && ability.test(p)){
            double depth=helper.getAffinityDepthOrElse(p,ability.affinity(),0);
            double min=Objects.requireNonNullElse(ability.bounds().getMin(),0d);
            amount=depth*scale;
            if(id.equals(AMAbilities.SLOWNESS)||id.equals(AMAbilities.SPEED))
                amount=(depth-min)*scale;
        }
        var old=instance.getModifier(uuid);
        if(!Double.isFinite(amount))amount=0d;
        // Full refresh on login/periodic tick must be idempotent and
        // not broadcast a remove+insert packet every time.
        if(old!=null && Math.abs(old.getAmount()-amount)<0.000001d
             &&old.getOperation()==op)return;
        if(old!=null)instance.removeModifier(old);
        if(amount!=0d)instance.addTransientModifier(new AttributeModifier(
            uuid,label+" Affinity",amount,op));""","idempotent ability refresh")
replace("common/handler/TickHandler.java",
"""        manaAndBurnoutRegen(player);
        handleAbilities(player);""",
"""        manaAndBurnoutRegen(player);
        handleAbilities(player);
        // Session startup, capability load and lock changes may occur
        // without a matching AffinityChangingEvent. Reconcile all six
        // effects idempotently, every 40 ticks instead of every tick.
        if(player.tickCount%40==0)
            AbilityHandler.refreshAllAttributes(player);""","periodic affinity reconcile")
p=src/"common/handler/TickHandler.java";s=p.read_text(encoding="utf-8")
start=s.index("        Ability lightHealthReduction = manager.get(AMAbilities.LIGHT_HEALTH_REDUCTION);")
end=s.index("            double penalty=-depth*4d;",start)
block=s[start:end]
expected="""        Ability lightHealthReduction = manager.get(AMAbilities.LIGHT_HEALTH_REDUCTION);
        Ability waterHealthReduction = manager.get(AMAbilities.WATER_HEALTH_REDUCTION);
        if ((lightHealthReduction != null
             && player.level().getBrightness(LightLayer.SKY, player.blockPosition()) == 15
             && lightHealthReduction.test(player))
            || (waterHealthReduction != null
                && player.isInWaterOrBubble()
                && waterHealthReduction.test(player))) {
            double depth;
            if (waterHealthReduction != null && lightHealthReduction != null) {
                depth = Math.max(helper.getAffinityDepth(player, lightHealthReduction.affinity()), helper.getAffinityDepth(player, waterHealthReduction.affinity()));
            } else {
                depth = helper.getAffinityDepthOrElse(player, Objects.requireNonNullElse(waterHealthReduction, lightHealthReduction).affinity(), 0);
            }
"""
if block!=expected:raise RuntimeError("CP11 v2.09 health condition drift:"+block[:300])
new="""        Ability lightHealthReduction = manager.get(AMAbilities.LIGHT_HEALTH_REDUCTION);
        Ability waterHealthReduction = manager.get(AMAbilities.WATER_HEALTH_REDUCTION);
        boolean inSun=lightHealthReduction != null
            && lightHealthReduction.test(player)
            && player.level().getBrightness(LightLayer.SKY,player.blockPosition())==15;
        boolean inWater=waterHealthReduction != null
            && waterHealthReduction.test(player)
            && player.isInWaterOrBubble();
        if(inSun || inWater){
            // Only the ACTUALLY active environmental weakness applies;
            // do not take the larger affinity depth just because that
            // ability exists in the registry.
            double depth=Math.max(
                inSun?helper.getAffinityDepthOrElse(player,lightHealthReduction.affinity(),0):0,
                inWater?helper.getAffinityDepthOrElse(player,waterHealthReduction.affinity(),0):0);
"""
s=s[:start]+new+s[end:]
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";t=props.read_text(encoding="utf-8")
if t.count("mod_version=1.5.0-restored.208")!=1:raise RuntimeError("CP11 v2.09 requires v2.08")
props.write_text(t.replace("mod_version=1.5.0-restored.208","mod_version=1.5.0-restored.209"),encoding="utf-8")
print("CP11 v2.09 affinity-lock saved through death sync, correct conditional health penalty, periodic idempotent reapply; Java build not run")
