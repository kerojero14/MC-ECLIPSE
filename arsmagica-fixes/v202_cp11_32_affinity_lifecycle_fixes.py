#!/usr/bin/env python3
"""CP11 v2.02: 32 pre-existing affinity abilities – genuine lifecycle fixes.

Existing upstream AMAbilities has 32 unique IDs, already handled in
AbilityHandler (22) and TickHandler (10). DO NOT duplicate any ability.
This corrects:
 - on affinity change, ALL active attributes recalculated, not only
   the changed affinity; extra STEP_ASSIST is now properly removed too
 - transient rather than permanent attribute modifiers prevent stale
   save/respawn buffs and trigger reapply on login/dimension switch
 - health penalty avoids remove/insert each tick; no resource churn
 - MAGIC_DAMAGE is offensive spell damage, not damage to caster
 - thorns avoid recursively reflecting THORNS damage in PvP.
All changes source-only; no compiled claims.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v202_cp11_affinity_32_runtime_lifecycle.py upstream")
root=Path(sys.argv[1])
folder=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/handler"
p=folder/"AbilityHandler.java"
s=p.read_text(encoding="utf-8")
def replace(needle,body,label):
 global s
 if s.count(needle)!=1:raise RuntimeError("CP11 ability handler source changed "+label+" count="+str(s.count(needle)))
 s=s.replace(needle,body,1)
replace("""    private static void affinityChangingPost(AffinityChangingEvent.Post event) {""",
"""    private static void affinityChangingPost(AffinityChangingEvent.Post event) {""","post annotation") # prove anchor
start=s.index("    private static void affinityChangingPost(")
end=s.index("    private static void spellCastPost(",start)
s=s[:start]+r"""    /** Reconcile all active abilities after ANY affinity changed.
     * The old handler removed six attributes globally then restored
     * only abilities whose affinity matched the one just updated,
     * silently deleting the other affinity's speed/step/swim bonuses.
     * Transient modifiers avoid permanent stale saved equipment effects.
     */
    static void refreshAllAttributes(Player player){
        if(player.level().isClientSide())return;
        var api=ArsMagicaAPI.get();
        var manager=player.level().registryAccess().registryOrThrow(Ability.REGISTRY_KEY);
        var helper=api.getAffinityHelper();
        refresh(player,manager,helper,AMAbilities.SWIM_SPEED,
            ForgeMod.SWIM_SPEED.get(),AbilityUUIDs.SWIM_SPEED,
            .5d,AttributeModifier.Operation.MULTIPLY_TOTAL,"Swim Speed");
        refresh(player,manager,helper,AMAbilities.HASTE,
            Attributes.ATTACK_SPEED,AbilityUUIDs.HASTE,
            .5d,AttributeModifier.Operation.MULTIPLY_TOTAL,"Haste");
        refresh(player,manager,helper,AMAbilities.GRAVITY,
            ForgeMod.ENTITY_GRAVITY.get(),AbilityUUIDs.GRAVITY,
            .5d,AttributeModifier.Operation.MULTIPLY_TOTAL,"Gravity");
        refresh(player,manager,helper,AMAbilities.SLOWNESS,
            Attributes.MOVEMENT_SPEED,AbilityUUIDs.SLOWNESS,
            -.1d,AttributeModifier.Operation.ADDITION,"Slowness");
        refresh(player,manager,helper,AMAbilities.SPEED,
            Attributes.MOVEMENT_SPEED,AbilityUUIDs.SPEED,
            .1d,AttributeModifier.Operation.ADDITION,"Speed");
        refresh(player,manager,helper,AMAbilities.STEP_ASSIST,
            ForgeMod.STEP_HEIGHT_ADDITION.get(),AbilityUUIDs.STEP_ASSIST,
            .4d,AttributeModifier.Operation.ADDITION,"Step Assist");
        Ability poison=manager.get(AMAbilities.POISON_RESISTANCE);
        if(poison!=null&&poison.test(player)&&player.hasEffect(MobEffects.POISON))
            player.removeEffect(MobEffects.POISON);
    }
    private static void refresh(Player p,
        net.minecraft.core.Registry<Ability> manager,
        com.github.minecraftschurlimods.arsmagicalegacy.api.affinity.IAffinityHelper helper,
        net.minecraft.resources.ResourceLocation id,
        net.minecraft.world.entity.ai.attributes.Attribute attribute,
        java.util.UUID uuid,double scale,
        AttributeModifier.Operation op,String label){
        var instance=p.getAttribute(attribute);
        if(instance==null)return;
        // Each ABI-stable UUID is owned by exactly one affinity modifier.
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
            label+" Affinity",amount,op));
    }

    private static void affinityChangingPost(AffinityChangingEvent.Post event) {
        refreshAllAttributes(event.getEntity());
    }

"""+s[end:]
# Required generic supplier compile-safe compared to Registry class (Registry imported fqcn).
needle="""        forgeBus.addListener(AbilityHandler::spellCastPost);"""
replace(needle,needle+"""
        forgeBus.addListener(AbilityHandler::onLogin);
        forgeBus.addListener(AbilityHandler::onRespawn);
        forgeBus.addListener(AbilityHandler::onDimensionChange);""","event init")
needle="""    private static void livingDeath(LivingDeathEvent event) {"""
replace(needle, r"""    private static void onLogin(net.minecraftforge.event.entity.player.PlayerEvent.PlayerLoggedInEvent event){
        refreshAllAttributes(event.getEntity());
    }
    private static void onRespawn(net.minecraftforge.event.entity.player.PlayerEvent.PlayerRespawnEvent event){
        refreshAllAttributes(event.getEntity());
    }
    private static void onDimensionChange(net.minecraftforge.event.entity.player.PlayerEvent.PlayerChangedDimensionEvent event){
        refreshAllAttributes(event.getEntity());
    }
""" + needle,"join lifecycle")
# Thorns self recursion in player-vs-player (DamageTypes.THORNS supported in 1.20.1)
replace("""if (ability != null && ability.test(player) && event.getSource().getEntity() != null) {
                event.getSource().getEntity().hurt(event.getSource(), (float) (event.getAmount() * helper.getAffinityDepthOrElse(player, ability.affinity(), 0)));
            }""",
"""if (ability != null && ability.test(player)
                && !event.getSource().is(DamageTypes.THORNS)
                && event.getSource().getEntity() instanceof LivingEntity attacker
                && attacker != player) {
                attacker.hurt(player.damageSources().thorns(player),
                    (float) (event.getAmount() * helper.getAffinityDepthOrElse(player, ability.affinity(), 0)));
            }""","thorns recursion")
replace("""if (ability != null && ability.test(player) && event.getSource().getEntity() instanceof EnderMan enderMan) {
                enderMan.hurt(event.getSource(), (float) (event.getAmount() * helper.getAffinityDepthOrElse(player, ability.affinity(), 0)));
            }""",
"""if (ability != null && ability.test(player)
                && !event.getSource().is(DamageTypes.THORNS)
                && event.getSource().getEntity() instanceof EnderMan enderMan) {
                enderMan.hurt(player.damageSources().thorns(player),
                    (float) (event.getAmount() * helper.getAffinityDepthOrElse(player, ability.affinity(), 0)));
            }""","enderman thorns recursion")
# Magic damage condition must be offensive: move only that small handler
old="""            ability = abilityRegistry.get(AMAbilities.MAGIC_DAMAGE);
            if (ability != null && ability.test(player) && event.getSource().is(DamageTypes.MAGIC)) {
                event.setAmount((float) (event.getAmount() * (1 + helper.getAffinityDepthOrElse(player, ability.affinity(), 0) / 2)));
            }
"""
if s.count(old)!=1:raise RuntimeError("magic-damage misplaced handler changed")
s=s.replace(old,"",1)
anchor="""            ability = abilityRegistry.get(AMAbilities.SMITE);"""
injection="""            // Offensive bonus belongs to the PLAYER DEALING MAGIC DAMAGE,
            // not the player RECEIVING IT (broken original port behavior).
            ability = abilityRegistry.get(AMAbilities.MAGIC_DAMAGE);
            if (ability != null && ability.test(player) && event.getSource().is(DamageTypes.MAGIC)) {
                event.setAmount((float) (event.getAmount() * (1 + helper.getAffinityDepthOrElse(player, ability.affinity(), 0) / 2)));
            }
"""
replace(anchor,injection+anchor,"magic outgoing")
p.write_text(s,encoding="utf-8")

# Stop permanent MAX_HEALTH modifier churn every server tick and
# avoid artificially persisting health penalties through logout.
p=folder/"TickHandler.java";s=p.read_text(encoding="utf-8")
old="""        maxHealth.removeModifier(AbilityUUIDs.HEALTH_REDUCTION);
        Ability lightHealthReduction = manager.get(AMAbilities.LIGHT_HEALTH_REDUCTION);"""
new="""        Ability lightHealthReduction = manager.get(AMAbilities.LIGHT_HEALTH_REDUCTION);"""
if s.count(old)!=1:raise RuntimeError("CP11 health tick anchor changed")
s=s.replace(old,new,1)
old="""            maxHealth.addPermanentModifier(new AttributeModifier(AbilityUUIDs.HEALTH_REDUCTION, "Health Reduction Ability", -depth * 4, AttributeModifier.Operation.ADDITION));
            if (player.getHealth() > player.getMaxHealth()) {
                player.setHealth(player.getMaxHealth());
            }
        }"""
new="""            double penalty=-depth*4d;
            AttributeModifier previous=maxHealth.getModifier(AbilityUUIDs.HEALTH_REDUCTION);
            if(previous==null||Math.abs(previous.getAmount()-penalty)>0.00001d){
                if(previous!=null)maxHealth.removeModifier(previous);
                if(penalty!=0d)maxHealth.addTransientModifier(new AttributeModifier(
                    AbilityUUIDs.HEALTH_REDUCTION,"Health Reduction Ability",
                    penalty,AttributeModifier.Operation.ADDITION));
            }
            if(player.getHealth()>player.getMaxHealth())
                player.setHealth(player.getMaxHealth());
        }else if(maxHealth.getModifier(AbilityUUIDs.HEALTH_REDUCTION)!=null){
            maxHealth.removeModifier(AbilityUUIDs.HEALTH_REDUCTION);
        }"""
if s.count(old)!=1:raise RuntimeError("CP11 health penalty add anchor changed")
p.write_text(s.replace(old,new,1),encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.201")!=1:raise RuntimeError("CP11 v2.02 follows v2.01")
p.write_text(s.replace("mod_version=1.5.0-restored.201",
                        "mod_version=1.5.0-restored.202"),encoding="utf-8")
print("CP11 v2.02 32 existing affinities preserved, refresh across all attributes, login/respawn, thorns recursion and outgoing magic bonus fixed; no build")
