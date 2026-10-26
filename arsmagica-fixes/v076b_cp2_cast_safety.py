#!/usr/bin/env python3
"""v0.76b CP2 survival/MP hardening: stop client side rejecting linked mana;
validate all spell costs; prohibit Toggle upkeep bypassing spell permissions,
silence and reagents on dedicated server.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v076b_cp2_cast_safety.py arsmagica-upstream")
root=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def edit(relative,before,after):
    p=root/relative
    s=p.read_text(encoding="utf-8")
    if s.count(before)!=1:raise RuntimeError(f"CP2 v0.76 source drift at {relative} ({s.count(before)} matches)")
    p.write_text(s.replace(before,after,1),encoding="utf-8")
spell="common/spell/Spell.java"
# v0.36's strict cost guard already exists and v0.75 keeps both spell
# link pools behind one server-authoritative affordability check.
# Do not replace/relax it or duplicate permission and mana deductions.
spell_text=(root/spell).read_text(encoding="utf-8")
for expected in (
    "EclipseSpellCastingGuard.validCost(mana)",
    "EclipseSpellCastingGuard.validCost(burnout)",
    "ManaLinkSupport.availableForCast(caster)",
    "EclipseManaLink.availableExtraMana(caster)",
    "if (!level.isClientSide()",
):
    if expected not in spell_text:
        raise RuntimeError(f"CP2 v0.76 stacking guard missing: {expected}")

toggle="common/spell/shape/EclipseOriginalToggle.java"
edit(toggle,
"""import net.minecraft.world.entity.LivingEntity;""",
"""import net.minecraft.world.entity.LivingEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.api.event.SpellEvent;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMMobEffects;
import com.github.minecraftschurlimods.arsmagicalegacy.server.AMPermissions;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.server.permission.PermissionAPI;
import net.minecraftforge.common.MinecraftForge;""")
edit(toggle,
"""            float cost=spell.mana(player);
            float fatigue=spell.burnout(player);
            if(!Float.isFinite(cost)||!Float.isFinite(fatigue)
                    ||cost<0||fatigue<0
                    ||mana.getMana(player)<cost
                    ||burnout.getMaxBurnout(player)-burnout.getBurnout(player)<fatigue) {
                stack.getTag().putBoolean(ACTIVE,false);continue;
            }
            var result=spells.invoke(spell,player,null,player.level(),
                    new EntityHitResult(player),0,1,false);
            if(!result.isSuccess()){
                stack.getTag().putBoolean(ACTIVE,false);continue;
            }
            mana.decreaseMana(player,cost,true);
            burnout.increaseBurnout(player,fatigue);""",
"""            float cost=spell.mana(player);
            float fatigue=spell.burnout(player);
            var reagents=spell.reagents(player);
            // Historical runningStacks cannot bypass server cast protections
            // just because their first shape is Toggle.
            if (!(player instanceof ServerPlayer serverPlayer)
                    || !PermissionAPI.getPermission(serverPlayer, AMPermissions.CAN_CAST_SPELL)
                    || player.hasEffect(AMMobEffects.SILENCE.get())
                    || !Float.isFinite(cost)||!Float.isFinite(fatigue)
                    ||cost<0||fatigue<0
                    ||mana.getMana(player)+com.github.minecraftschurlimods.arsmagicalegacy.common.magic.EclipseManaLink.availableExtraMana(player)<cost
                    ||burnout.getMaxBurnout(player)-burnout.getBurnout(player)<fatigue
                    ||!spells.hasReagents(player,reagents)
                    ||MinecraftForge.EVENT_BUS.post(new SpellEvent.Cast.Pre(player,spell))) {
                stack.getTag().putBoolean(ACTIVE,false);continue;
            }
            var result=spells.invoke(spell,player,null,player.level(),
                    new EntityHitResult(player),0,1,false);
            if(!result.isSuccess()){
                stack.getTag().putBoolean(ACTIVE,false);continue;
            }
            float owned=Math.min(cost,Math.max(0f,mana.getMana(player)));
            if(owned>0f)mana.decreaseMana(player,owned,true);
            if(cost-owned>0f)
                com.github.minecraftschurlimods.arsmagicalegacy.common.magic.EclipseManaLink.spendDeficit(player,cost-owned);
            burnout.increaseBurnout(player,fatigue);
            spells.consumeReagents(player,reagents);
            MinecraftForge.EVENT_BUS.post(new SpellEvent.Cast.Post(player,spell));""")
manaLink="common/magic/EclipseManaLink.java"
edit(manaLink,
"""        for (LivingEntity donor:activeDonors(recipient)) {
            total+=Math.max(0f,mana.getMana(donor));
        }
        return total;""",
"""        for (LivingEntity donor:activeDonors(recipient)) {
            float balance=mana.getMana(donor);
            if(Float.isFinite(balance) && balance>0f)
                total=Math.min(Float.MAX_VALUE/4f,total+balance);
        }
        return total;""")
edit(manaLink,
"""        for (LivingEntity donor:activeDonors(recipient)) {
            float amount=Math.min(left,Math.max(0f,helper.getMana(donor)));
            if(amount<=0)continue;""",
"""        for (LivingEntity donor:activeDonors(recipient)) {
            float balance=helper.getMana(donor);
            if(!Float.isFinite(balance) || balance<=0f)continue;
            float amount=Math.min(left,balance);
            if(amount<=0)continue;""")
print("PASS CP2 v0.76b: client-safe linked mana, valid costs, Toggle server permissions/events/reagents + bounded donor amounts")
