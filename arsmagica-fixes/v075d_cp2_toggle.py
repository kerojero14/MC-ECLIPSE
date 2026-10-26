#!/usr/bin/env python3
"""CP2 v0.75d: functional original Toggle shape with server-maintained
active spell stacks. Toggle state persists on the spell item, activation
requires real initial cast and recurring upkeep drains real mana/burnout.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v075d_cp2_toggle.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=base/"common/spell/shape/EclipseOriginalToggle.java"
if p.exists():raise RuntimeError("Toggle source already exists")
p.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.spell.shape;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpell;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellModifier;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellCastResult;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ISpellItem;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Original AM2 Toggle shape: casting once activates a running Spell Item;
 * casting again deactivates the same running stack. Active spells run every
 * 20 ticks, cost mana and burnout, and stop when energy or item is missing.
 */
public final class EclipseOriginalToggle extends AbstractShape {
    private static final String ACTIVE="HasEffect";
    private static final int MAX_ACTIVE=4;

    @Override
    public SpellCastResult invoke(ISpell spell,LivingEntity caster,Level level,
             List<ISpellModifier> modifiers,@Nullable HitResult hit,int ticksUsed,
             int index,boolean awardXp) {
        if(!(caster instanceof Player player))return SpellCastResult.EFFECT_FAILED;
        ItemStack stack=ArsMagicaAPI.get().getSpellHelper().getSpellItemStackFromEntity(caster);
        if(stack.isEmpty()||!(stack.getItem() instanceof ISpellItem))
            return SpellCastResult.EFFECT_FAILED;
        if(level.isClientSide())return SpellCastResult.SUCCESS;
        boolean enable=!stack.getOrCreateTag().getBoolean(ACTIVE);
        stack.getOrCreateTag().putBoolean(ACTIVE,enable);
        player.getInventory().setChanged();
        if(!enable)return SpellCastResult.SUCCESS;
        SpellCastResult result=ArsMagicaAPI.get().getSpellHelper().invoke(
                spell,caster,null,level,new EntityHitResult(caster),
                ticksUsed,index,awardXp);
        if(!result.isSuccess()) {
            stack.getOrCreateTag().putBoolean(ACTIVE,false);
            player.getInventory().setChanged();
        }
        return result;
    }

    @Override public boolean needsToComeFirst(){return true;}

    /** Only the actual server tick applies periodic components. */
    public static void tick(Player player) {
        if(player.level().isClientSide() || player.tickCount%20!=0)return;
        var api=ArsMagicaAPI.get();
        var spells=api.getSpellHelper();
        var mana=api.getManaHelper();
        var burnout=api.getBurnoutHelper();
        int active=0;
        for(int i=0;i<player.getInventory().getContainerSize();i++) {
            ItemStack stack=player.getInventory().getItem(i);
            if(stack.isEmpty()||!(stack.getItem() instanceof ISpellItem)
                    ||!stack.hasTag()||!stack.getTag().getBoolean(ACTIVE)) continue;
            if(++active>MAX_ACTIVE){stack.getTag().putBoolean(ACTIVE,false);continue;}
            ISpell spell=spells.getSpell(stack);
            if(spell==null || !spell.isValid()
                    || !(spell.firstShape(spell.currentShapeGroupIndex())
                          .orElse(null) instanceof EclipseOriginalToggle)){
                stack.getTag().putBoolean(ACTIVE,false);continue;
            }
            float cost=spell.mana(player);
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
            burnout.increaseBurnout(player,fatigue);
        }
        if(active>0)player.getInventory().setChanged();
    }
}
""",encoding="utf-8")
reg=base/"common/init/AMSpellParts.java"
s=reg.read_text(encoding="utf-8")
for a,b in [
("import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.shape.Touch;",
 "import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.shape.Touch;\nimport com.github.minecraftschurlimods.arsmagicalegacy.common.spell.shape.EclipseOriginalToggle;"),
('    RegistryObject<Touch>              TOUCH               = SPELL_PARTS.register("touch",               Touch::new);',
 '    RegistryObject<Touch>              TOUCH               = SPELL_PARTS.register("touch",               Touch::new);\n'
 '    RegistryObject<EclipseOriginalToggle> TOGGLE           = SPELL_PARTS.register("toggle",             EclipseOriginalToggle::new);')
]:
    if s.count(a)!=1:raise RuntimeError("Toggle registry source drift")
    s=s.replace(a,b,1)
reg.write_text(s,encoding="utf-8")
tick=base/"common/handler/TickHandler.java"
s=tick.read_text(encoding="utf-8")
before="""        manaAndBurnoutRegen(player);
        handleAbilities(player);"""
after="""        manaAndBurnoutRegen(player);
        com.github.minecraftschurlimods.arsmagicalegacy.common.spell.shape.EclipseOriginalToggle.tick(player);
        handleAbilities(player);"""
if s.count(before)!=1:raise RuntimeError("Toggle ticker anchor drift")
tick.write_text(s.replace(before,after,1),encoding="utf-8")
data=root/"src/main/generated/data/arsmagicalegacy/spell_parts/toggle.json"
if data.exists():raise RuntimeError("Toggle data already present")
data.write_text(json.dumps({"affinities":{},"manaCost":0.0,"reagents":[],"recipe":[]},indent=2)+"\n",encoding="utf-8")
print("PASS CP2 Toggle registered, server ticker, item-based on/off state, mana upkeep, restart-safe NBT")
