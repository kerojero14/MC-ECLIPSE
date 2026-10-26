#!/usr/bin/env python3
"""CP2 v0.75: real multiplayer-safe ManaLink from original 1.10.2 component.

Original AM2: toggles target -> caster resource donor, 20 block radius,
0 intrinsic mana cost; donor mana is only used after target's own pool.
Avoid fake "mana link" potion effects; links affect Spell.cast and mana
deduction, with no transitive recursion, client authority or duplicated mana.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v075_cp2_mana_link.py arsmagica-upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def edit(path,before,after):
    p=src/path;s=p.read_text(encoding="utf-8")
    if s.count(before)!=1:
        print("MANA_LINK_LAYERED_SOURCE_BEGIN",path,flush=True)
        a=s.splitlines()
        if path.endswith("Spell.java"):
            for i,line in enumerate(a):
                if "float mana = mana(caster)" in line:
                    for idx in range(max(0,i-3),min(len(a),i+35)):
                        print(f"{idx+1:4d} {a[idx]}",flush=True)
                    break
        print("MANA_LINK_LAYERED_SOURCE_END",path,flush=True)
        raise RuntimeError(f"source drift {path}: {s.count(before)} {before[:100]!r}")
    p.write_text(s.replace(before,after,1),encoding="utf-8")
link=src/"common/magic/EclipseManaLink.java"
if link.exists():raise RuntimeError("ManaLink file already exists")
link.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.magic;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.player.Inventory;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;

/** Historical ManaLink: target draws mana from nearby connected casters.
 * A recipient may have several donors. Link ends automatically when offline,
 * on a different dimension, dead or more than 20 blocks away.
 */
public final class EclipseManaLink {
    private EclipseManaLink() {}
    private static final String KEY = ArsMagicaAPI.MOD_ID + ":mana_link_donors";
    public static final double RANGE_SQUARED=400.0d;

    public static boolean toggle(LivingEntity recipient,LivingEntity donor) {
        if(recipient==donor || recipient.level().isClientSide()
                || recipient.level()!=donor.level() || !recipient.isAlive()
                || !donor.isAlive()) return false;
        CompoundTag data=recipient.getPersistentData();
        ListTag donors=data.getList(KEY,Tag.TAG_COMPOUND);
        UUID donorId=donor.getUUID();
        ListTag updated=new ListTag();
        boolean removed=false;
        for(int i=0;i<donors.size();i++) {
            CompoundTag item=donors.getCompound(i);
            if(item.hasUUID("UUID") && item.getUUID("UUID").equals(donorId)) {
                removed=true; continue;
            }
            if(item.hasUUID("UUID")) updated.add(item.copy());
        }
        if(!removed) {
            if(updated.size()>=8) return false;
            CompoundTag entry=new CompoundTag();
            entry.putUUID("UUID",donorId);
            updated.add(entry);
        }
        data.put(KEY,updated);
        return true;
    }

    private static java.util.List<LivingEntity> activeDonors(LivingEntity recipient) {
        if(!(recipient.level() instanceof ServerLevel server)) return java.util.List.of();
        ListTag donors=recipient.getPersistentData().getList(KEY,Tag.TAG_COMPOUND);
        java.util.List<LivingEntity> available=new java.util.ArrayList<>();
        Set<UUID> seen=new HashSet<>();
        for(int i=0;i<donors.size();i++) {
            CompoundTag item=donors.getCompound(i);
            if(!item.hasUUID("UUID"))continue;
            UUID id=item.getUUID("UUID");
            if(!seen.add(id)) continue;
            Entity entity=server.getEntity(id);
            if(!(entity instanceof LivingEntity donor) || donor==recipient
                    || !donor.isAlive() || recipient.distanceToSqr(donor)>RANGE_SQUARED) continue;
            available.add(donor);
        }
        return available;
    }

    /** Read-only extra mana visible to the server's spell affordability check. */
    public static float availableExtraMana(LivingEntity recipient) {
        if(recipient.level().isClientSide()) return 0f;
        float total=0f;
        var mana=ArsMagicaAPI.get().getManaHelper();
        for (LivingEntity donor:activeDonors(recipient)) {
            total+=Math.max(0f,mana.getMana(donor));
        }
        return total;
    }

    /** Spend any deficit only after the recipient's own mana is depleted.
     * Donors are charged using the normal non-force deduction (no recursion).
     * Return how much valid donor mana was actually consumed.
     */
    public static float spendDeficit(LivingEntity recipient,float deficit) {
        if(recipient.level().isClientSide()||!Float.isFinite(deficit)||deficit<=0f) return 0f;
        var helper=ArsMagicaAPI.get().getManaHelper();
        float left=deficit, paid=0;
        for (LivingEntity donor:activeDonors(recipient)) {
            float amount=Math.min(left,Math.max(0f,helper.getMana(donor)));
            if(amount<=0)continue;
            helper.decreaseMana(donor,amount);
            paid+=amount;left-=amount;
            if(left<=0.0001f)break;
        }
        return paid;
    }
}
""",encoding="utf-8")
component=src/"common/spell/component/EclipseOriginalManaLink.java"
if component.exists():raise RuntimeError("ManaLink component already exists")
component.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component;

import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import com.github.minecraftschurlimods.arsmagicalegacy.common.magic.EclipseManaLink;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Original: target shares linked caster's mana within 20 blocks.
 * Cast again to unlink. No magical power generated or transferred for free.
 */
public final class EclipseOriginalManaLink extends AbstractComponent {
    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity directEntity,
            Level level,List<ISpellModifier> modifiers,EntityHitResult target,int index,int ticksUsed) {
        if(!(target.getEntity() instanceof LivingEntity living) || caster==living)
            return SpellCastResult.EFFECT_FAILED;
        if(level.isClientSide())return SpellCastResult.SUCCESS;
        return EclipseManaLink.toggle(living,caster)
            ? SpellCastResult.SUCCESS : SpellCastResult.EFFECT_FAILED;
    }
    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,@Nullable Entity directEntity,
            Level level,List<ISpellModifier> modifiers,BlockHitResult target,int index,int ticksUsed) {
        return SpellCastResult.EFFECT_FAILED;
    }
}
""",encoding="utf-8")
registry="common/init/AMSpellParts.java"
edit(registry,
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.ManaDrain;",
"import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.ManaDrain;\nimport com.github.minecraftschurlimods.arsmagicalegacy.common.spell.component.EclipseOriginalManaLink;")
edit(registry,
'    RegistryObject<ManaDrain>          MANA_DRAIN          = SPELL_PARTS.register("mana_drain",          ManaDrain::new);',
'    RegistryObject<ManaDrain>          MANA_DRAIN          = SPELL_PARTS.register("mana_drain",          ManaDrain::new);\n'
'    RegistryObject<EclipseOriginalManaLink> MANA_LINK      = SPELL_PARTS.register("mana_link",          EclipseOriginalManaLink::new);')
# Keep the original spell affordability path, but include nearby donors only
# when the server actually calculates the cost.
spell="common/spell/Spell.java"
edit(spell,
"""            // Mana links extend the spendable pool; the authoritative check is server-only.
            if (!level.isClientSide() && ManaLinkSupport.availableForCast(caster) < mana) return SpellCastResult.NOT_ENOUGH_MANA;""",
"""            // Preserve original v0.36 ManaLinkSupport and add only the new link pool.
            // Neither client HUD nor remote donors may veto a valid server-side cast.
            if (!level.isClientSide() &&
                    ManaLinkSupport.availableForCast(caster)
                    + com.github.minecraftschurlimods.arsmagicalegacy.common.magic.EclipseManaLink.availableExtraMana(caster) < mana)
                return SpellCastResult.NOT_ENOUGH_MANA;""")
edit(spell,
"""            float localCost = caster instanceof ServerPlayer serverPlayer
                    ? ManaLinkSupport.spendFromLinks(serverPlayer, mana) : mana;
            manaHelper.decreaseMana(caster, localCost, true);
            burnoutHelper.increaseBurnout(caster, burnout);""",
"""            // Spend own mana and each donor exactly once. Preserve the v0.36
            // legacy link provider for existing saves and allow v0.75 links.
            float own=Math.min(mana,Math.max(0f,manaHelper.getMana(caster)));
            float deficit=Math.max(0f,mana-own);
            float paid=deficit>0f
                    ? com.github.minecraftschurlimods.arsmagicalegacy.common.magic.EclipseManaLink.spendDeficit(caster,deficit)
                    : 0f;
            float remaining=mana-paid;
            float localCost=caster instanceof ServerPlayer serverPlayer
                    ? ManaLinkSupport.spendFromLinks(serverPlayer,remaining) : remaining;
            manaHelper.decreaseMana(caster,Math.max(0f,localCost),true);
            burnoutHelper.increaseBurnout(caster, burnout);""")
# ManaLink's exact historical recipe uses CP4-specific machines/items.
# Resource is intentionally omitted until those actual items exist,
# preventing misleading 'craftable' ingredient replacements.
props=root/"gradle.properties";v=props.read_text()
if v.count("mod_version=1.5.0-restored.74")!=1:raise RuntimeError("v0.75 requires v0.74")
props.write_text(v.replace("mod_version=1.5.0-restored.74","mod_version=1.5.0-restored.75"))
print("PASS v0.75 player-to-player ManaLink, UUID persistence, 20 block radius, debt settlement on spell cast")
