#!/usr/bin/env python3
"""CP2 v2.88: malformed/legacy spell item safety.

The upstream Spell.partsWithModifiers() assumes both the first component
and a usable shape-group pair exist. Missing/empty lists previously threw
NoSuchElementException or IndexOutOfBoundsException during modifier
resolution. Keep the valid-spell path unchanged; invalid NBT must fail
closed instead of crashing the game or server.

Minecraft/Forge execution is deferred to CP15.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v288_cp2_invalid_spell_modifier_guard.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/spell/Spell.java"
s=p.read_text(encoding="utf-8")
before="""        ArrayList<Pair<ISpellPart, List<ISpellModifier>>> pwm = new ArrayList<>(spellStack().partsWithModifiers());
        LinkedList<Pair<? extends ISpellPart, List<ISpellModifier>>> shapesWithModifiers = new LinkedList<>();
        shapeGroup.ifPresentOrElse(group -> {
            shapesWithModifiers.addAll(group.shapesWithModifiers());
            Pair<? extends ISpellPart, List<ISpellModifier>> last = shapesWithModifiers.getLast();"""
after="""        ArrayList<Pair<ISpellPart, List<ISpellModifier>>> pwm = new ArrayList<>(spellStack().partsWithModifiers());
        // Broken legacy spell NBT can contain no component at all.
        // A well-formed spell always provides this first pair; don't
        // remove index zero or evaluate modifiers on empty spell data.
        if (pwm.isEmpty()) return List.of();
        LinkedList<Pair<? extends ISpellPart, List<ISpellModifier>>> shapesWithModifiers = new LinkedList<>();
        shapeGroup.ifPresentOrElse(group -> {
            shapesWithModifiers.addAll(group.shapesWithModifiers());
            // Empty or invalid shape-group data is not a castable spell.
            // Never dereference getLast() on an empty legacy group.
            if (shapesWithModifiers.isEmpty()) {
                pwm.clear();
                return;
            }
            Pair<? extends ISpellPart, List<ISpellModifier>> last = shapesWithModifiers.getLast();"""
if s.count(before)!=1:raise RuntimeError("CP2 v2.88 Spell.partsWithModifiers upstream drift")
p.write_text(s.replace(before,after,1),encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.287")!=1:
 raise RuntimeError("CP2 v2.88 requires CP1 v2.87")
props.write_text(v.replace("mod_version=1.5.0-restored.287",
                            "mod_version=1.5.0-restored.288",1),encoding="utf-8")
print("CP2 v2.88 source: malformed first component or empty shapes no longer crash modifier evaluation; existing valid-spell behavior untouched")
