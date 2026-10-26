#!/usr/bin/env python3
"""Ensure no privilege/reagent/mana bypass in original Toggle running spells."""
import sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v076b_cast_safety.py arsmagica-upstream")
base=Path(sys.argv[1])/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
spell=(base/"common/spell/Spell.java").read_text()
toggle=(base/"common/spell/shape/EclipseOriginalToggle.java").read_text()
link=(base/"common/magic/EclipseManaLink.java").read_text()
assert 'if (!level.isClientSide() &&' in spell
assert 'EclipseSpellCastingGuard.validCost(mana)' in spell
assert 'EclipseSpellCastingGuard.validCost(burnout)' in spell
assert 'ManaLinkSupport.availableForCast(caster)' in spell
for x in ("PermissionAPI.getPermission(serverPlayer, AMPermissions.CAN_CAST_SPELL)",
          "player.hasEffect(AMMobEffects.SILENCE.get())",
          "spells.hasReagents(player,reagents)",
          "spells.consumeReagents(player,reagents)",
          "EclipseManaLink.spendDeficit(player,cost-owned)",
          "SpellEvent.Cast.Pre(player,spell)",
          "SpellEvent.Cast.Post(player,spell)"):
    assert x in toggle,x
assert "Float.isFinite(balance)" in link
print("PASS original CP2 linked-Mana/Toggle survival-authority and exploit gates")
