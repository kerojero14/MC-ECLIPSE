#!/usr/bin/env python3
"""CP1 v0.69 static tests: written spell recipe gives correct in-game directions."""
import json,sys
from pathlib import Path
if len(sys.argv)!=2:raise SystemExit("Usage: test_v069_spell_recipe_tooltips.py arsmagica-upstream")
root=Path(sys.argv[1])
src=(root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/common/item/SpellRecipeItem.java").read_text()
assert 'void appendHoverText(ItemStack stack' in src
assert 'ISpell recipe=ArsMagicaAPI.get().getSpellHelper().getSpell(stack)' in src
assert 'recipe.isEmpty() || !recipe.isValid()' in src
for name in ("invalid","lectern","ingredients","book"):
 assert f'tooltip.arsmagicalegacy.recipe_help.{name}' in src
langs=[]
for language in ("de_de","en_us"):
 p=root/"src/main/generated/assets/arsmagicalegacy/lang"/(language+".json")
 obj=json.loads(p.read_text(encoding="utf-8"))
 for name in ("invalid","lectern","ingredients","book"):
  assert obj[f"tooltip.arsmagicalegacy.recipe_help.{name}"].strip()
 langs.append(set(obj.keys()))
assert {"tooltip.arsmagicalegacy.recipe_help."+n for n in ("invalid","lectern","ingredients","book")}.issubset(langs[0]&langs[1])
assert 'getSpellHelper().getSpell(stack) != ISpell.EMPTY' in src
assert 'placeInLectern(' in src
assert 'api.openSpellRecipeGui(level, player, stack);' in src
assert 'mod_version=1.5.0-restored.69' in (root/"gradle.properties").read_text()
print("PASS v0.69: localized tooltip, no bypass to Lectern or magical progression")
