#!/usr/bin/env python3
"""CP2 original JAR exact semantics and Forge 1.20.1 integration assertions."""
import json,sys,struct
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v073_cp2_mark_recall.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
data=root/"src/main/generated"
mark=(src/"common/spell/component/EclipseOriginalMark.java").read_text()
recall=(src/"common/spell/component/Recall.java").read_text()
registry=(src/"common/init/AMSpellParts.java").read_text()
assert 'SPELL_PARTS.register("mark", EclipseOriginalMark::new)' in registry
assert registry.count('SPELL_PARTS.register("mark"')==1
assert 'if(!(target.getEntity() instanceof LivingEntity))' in mark
assert 'if(getMark(caster)!=null)' in mark
assert 'clearMark(caster)' in mark
assert 'setMark(caster,target.getLocation(),level)' in mark
assert 'holder.put(MARK,mark);' in mark
assert 'Player.PERSISTED_NBT_TAG' in mark
assert 'mark.putString(DIM,level.dimension().location().toString())' in mark
assert 'mark.putDouble(X,position.x())' in mark
assert 'mark.putDouble(Y,position.y())' in mark
assert 'mark.putDouble(Z,position.z())' in mark
assert 'data.contains(X,Tag.TAG_DOUBLE)' in recall
assert 'CompoundTag mark = EclipseOriginalMark.getMark(caster);' in recall
assert 'return performRecall(victim, level, mark)' in recall
assert 'if (stack.isEmpty() || !stack.hasTag()) return SpellCastResult.EFFECT_FAILED;' in recall
assert 'if (!destinationSafe(entity, level, destination)) return false;' in recall
spell=json.loads((data/"data/arsmagicalegacy/spell_parts/mark.json").read_text())
assert spell["manaCost"]==5.0 and spell["affinities"]=={} and spell["reagents"]==[]
assert [v["ingredient"]["item"] for v in spell["recipe"]]==["arsmagicalegacy:red_rune","minecraft:map"]
skill=json.loads((data/"data/arsmagicalegacy/arsmagicalegacy/skill/mark.json").read_text())
assert skill["parents"]==["arsmagicalegacy:transplace"] and skill["occulus_tab"]=="arsmagicalegacy:utility"
image=(data/"assets/arsmagicalegacy/textures/skill/mark.png").read_bytes()
assert image.startswith(b'\x89PNG\r\n\x1a\n') and struct.unpack(">II",image[16:24])==(16,16)
locale=json.loads((data/"assets/arsmagicalegacy/lang/en_us.json").read_text())
assert locale["skill.arsmagicalegacy.mark.name"]=="Mark"
game=(root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseOriginalMarkGameTests.java").read_text()
assert game.count('@GameTest(template="empty"')==3
assert 'mod_version=1.5.0-restored.73' in (root/"gradle.properties").read_text()
print("PASS CP2 v0.73 Mark+Recall source, original red-rune/map recipe, real metadata and 3 Forge scenario registrations")
