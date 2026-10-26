#!/usr/bin/env python3
"""v0.69 CP1: contextual Arcane Spell Recipe tooltip for in-game crafting.

The former recipe book gave no useful instruction in its inventory tooltip.
Real recipe item now tells players about Lectern, Altar, item order, etherium
and the Arcane Compendium guide; valid book/skill checks remain unchanged.
"""
import json
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v069_spell_recipe_tooltips.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/item/SpellRecipeItem.java"
s=java.read_text(encoding="utf-8")
hook="""    @Override
    public Component getName(ItemStack pStack) {"""
if s.count(hook)!=1:raise RuntimeError("SpellRecipeItem tooltip insertion point changed")
replacement="""    /** Survival crafting hint: this book is a RECIPE, not a castable spell.
     * It must be placed on a lectern beside an active powered Crafting Altar.
     * No creative-only dependency, no inventory auto-crafting.
     */
    @Override
    public void appendHoverText(ItemStack stack, @org.jetbrains.annotations.Nullable Level level,
                                java.util.List<Component> lines,
                                net.minecraft.world.item.TooltipFlag flag) {
        super.appendHoverText(stack, level, lines, flag);
        ISpell recipe=ArsMagicaAPI.get().getSpellHelper().getSpell(stack);
        if(recipe.isEmpty() || !recipe.isValid()) {
            lines.add(Component.translatable("tooltip.arsmagicalegacy.recipe_help.invalid"));
            return;
        }
        lines.add(Component.translatable("tooltip.arsmagicalegacy.recipe_help.lectern"));
        lines.add(Component.translatable("tooltip.arsmagicalegacy.recipe_help.ingredients"));
        lines.add(Component.translatable("tooltip.arsmagicalegacy.recipe_help.book"));
    }

"""
java.write_text(s.replace(hook,replacement+hook),encoding="utf-8")
langdir=root/"src/main/generated/assets/arsmagicalegacy/lang"
texts={
"en_us":{
"tooltip.arsmagicalegacy.recipe_help.invalid":"This is not a valid written Spell Recipe. Use the Inscription Table.",
"tooltip.arsmagicalegacy.recipe_help.lectern":"Place this recipe on a Lectern beside a fully built Crafting Altar.",
"tooltip.arsmagicalegacy.recipe_help.ingredients":"Supply Etherium and throw each requested ingredient in the shown order.",
"tooltip.arsmagicalegacy.recipe_help.book":"Guide: Arcane Compendium > Mechanics > First Spell: 5 Steps."
},
"de_de":{
"tooltip.arsmagicalegacy.recipe_help.invalid":"Kein gueltiges Zauberrezept. Am Inschriftentisch neu schreiben.",
"tooltip.arsmagicalegacy.recipe_help.lectern":"Dieses Rezept auf ein Lesepult beim vollstaendigen Crafting Altar legen.",
"tooltip.arsmagicalegacy.recipe_help.ingredients":"Etherium bereitstellen und jede angezeigte Zutat der Reihe nach einwerfen.",
"tooltip.arsmagicalegacy.recipe_help.book":"Anleitung: Arcane Compendium > Mechaniken > Erster Zauber."
}}
for language,entries in texts.items():
 target=langdir/(language+".json")
 if target.is_file():
  data=json.loads(target.read_text(encoding="utf-8"))
 else:
  target.parent.mkdir(parents=True,exist_ok=True)
  data={}
 for k,v in entries.items():
  if k in data:raise RuntimeError("Tooltip localization key already exists: "+k)
  data[k]=v
 target.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties";txt=props.read_text(encoding="utf-8")
if txt.count("mod_version=1.5.0-restored.68")!=1:raise RuntimeError("v0.69 requires v0.68")
props.write_text(txt.replace("mod_version=1.5.0-restored.68","mod_version=1.5.0-restored.69"),encoding="utf-8")
print("PASS v0.69 CP1: actual spell recipe inventory tooltip for missing altar/lectern steps; en_us + de_de")
