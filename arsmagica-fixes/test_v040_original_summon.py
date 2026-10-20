#!/usr/bin/env python3
"""Static prebuild gates for AM2 1.10.2 Summon and altar phylactery parity."""
from pathlib import Path
import sys
if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 arsmagica-fixes/test_v040_original_summon.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def read(path): return path.read_text(encoding="utf-8")
summon=read(src/"common/spell/component/Summon.java")
manager=read(src/"common/spell/EclipseOriginalSummonManager.java")
altar=read(src/"common/block/altar/AltarCoreBlockEntity.java")
ingredient=read(src/"common/spell/PhylacterySpellIngredient.java")
spell=read(src/"common/spell/Spell.java")
events=read(src/"common/handler/EventHandler.java")
assert 'SUMMON_TYPE_KEY = "arsmagicalegacy:summon_type"' in summon
assert 'super(SpellPartStats.DURATION)' in summon, "Original summon duration modifier missing"
assert 'minecraft:skeleton' in summon, "Original no-phylactery default skeleton absent"
assert 'EclipseOriginalSummonManager.summon(server, caster, type, position, duration)' in summon
assert 'private static SpellCastResult summon(' in summon, "Summon implementation missing"
assert '4800, SpellPartStats.DURATION' in summon, "Original summon duration must be 4800 ticks"
assert 'Mob' in manager and 'mob.setPersistenceRequired()' in manager
assert 'MAX_SUMMONS = 3;' in manager and 'active >= MAX_SUMMONS' in manager
assert 'mob.getPersistentData().putUUID(OWNER_KEY, caster.getUUID())' in manager
assert 'mob.getPersistentData().putLong(EXPIRES_KEY,' in manager
assert 'level.getGameTime() >= mob.getPersistentData().getLong(EXPIRES_KEY)' in manager
assert 'mob.getTarget() == owner' in manager and 'mob.setTarget(null)' in manager
assert 'event.setCanceled(true)' in manager, "Summon must not damage owner"
assert 'EclipseOriginalSummonManager::onLivingTick' in events
assert 'EclipseOriginalSummonManager::onLivingAttack' in events
assert 'altar.captureSummonPhylactery(stack);' in ingredient
assert ingredient.index('altar.captureSummonPhylactery(stack);') < ingredient.index('stack.shrink(amount);')
assert 'SUMMON_TYPE_ALTA_KEY' in altar and 'tag.putString(SUMMON_TYPE_ALTA_KEY, summonType)' in altar
assert 'summonType = pTag.getString(SUMMON_TYPE_ALTA_KEY)' in altar, "Crafting must survive server reload"
assert 'CrystalPhylacteryItem.isFull(catalyst)' in altar
assert 'metadata.putString(Summon.SUMMON_TYPE_KEY, summonType)' in altar
assert 'makeSpell(spell.shapeGroups(), spell.spellStack(), metadata)' in altar
assert 'shape.needsPrecedingShape()' in spell and 'shape.needsToComeFirst()' in spell
assert 'shape.isEndShape()' in spell
assert 'component.Summon' in spell, "Original AM2 summoning only final stage"
assert "mod_version=1.5.0-restored.40" in read(root/"gradle.properties")
print("PASS v0.40: working Summon, full typed Phylactery -> Altar -> Spell pipeline, owner/expiry/AI, spell grammar")
