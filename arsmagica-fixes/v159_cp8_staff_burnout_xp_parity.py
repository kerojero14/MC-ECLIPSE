#!/usr/bin/env python3
"""CP8 v1.59: fix Spell Staff burnout/XP parity for server-side real casts.

ISpell.cast(..., consume=false) skips vanilla burnout enforcement, while the
earlier staff debited its own mana. This patch checks burnout capacity,
increments burnout only on success, and permits ordinary skill XP/affinity
effects using awardXp=true. Reagents still checked/consumed explicitly by
v1.55. Channel ticks use same path, including abort on insufficient burnout.
No Forge Actions used.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v159_cp8_staff_burnout_xp_parity.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/item/EclipseSpellStaffItem.java"
s=p.read_text(encoding="utf-8")
def patch(old,new):
 global s
 if s.count(old)!=1:raise RuntimeError("CP8 v1.59 drift: "+repr(old[:95]))
 s=s.replace(old,new,1)
patch("""        return charge(staff)>=required
            && spellHelper.hasReagents(player,spell.reagents(player));""",
"""        var burnout=ArsMagicaAPI.get().getBurnoutHelper();
        float burnoutCost=spell.burnout(player);
        return Float.isFinite(burnoutCost) && burnoutCost>=0f
            && burnout.getMaxBurnout(player)-burnout.getBurnout(player)>=burnoutCost
            && charge(staff)>=required
            && spellHelper.hasReagents(player,spell.reagents(player));""")
patch("""        SpellCastResult result=spell.cast(player,level,tick,false,false);
        if(!result.isSuccess())return false;
        ArsMagicaAPI.get().getSpellHelper().consumeReagents(player,spell.reagents(player));""",
"""        // The staff pays its mana itself, but vanilla Spell.cast(false)
        // deliberately skips burnout. Respect burnout limits, then apply
        // the real player's burnout only after a successful component cast.
        float burnoutCost=Math.max(0f,spell.burnout(player));
        SpellCastResult result=spell.cast(player,level,tick,false,true);
        if(!result.isSuccess())return false;
        var api=ArsMagicaAPI.get();
        if(burnoutCost>0f)api.getBurnoutHelper().increaseBurnout(player,burnoutCost);
        api.getSpellHelper().consumeReagents(player,spell.reagents(player));""")
p.write_text(s,encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.158")!=1:
 raise RuntimeError("CP8 v1.59 requires v1.58")
props.write_text(s.replace("mod_version=1.5.0-restored.158",
                           "mod_version=1.5.0-restored.159"),encoding="utf-8")
print("CP8 v1.59: real server Cast XP + burnout checks/accounting staged; no build.")
