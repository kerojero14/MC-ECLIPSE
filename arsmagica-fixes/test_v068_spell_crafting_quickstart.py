#!/usr/bin/env python3
"""v0.68 quickstart resource & progression regression checks."""
from pathlib import Path
import json
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: test_v068_spell_crafting_quickstart.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/generated/assets/arsmagicalegacy/patchouli_books/arcane_compendium"
for lang in ("en_us","de_de"):
    source=base/lang/"entries/mechanics/first_spell.json"
    assert source.is_file(),f"Missing localized guide {lang}"
    obj=json.loads(source.read_text(encoding="utf-8"))
    assert obj["category"]=="arsmagicalegacy:mechanics"
    assert obj["priority"] is True
    assert obj["icon"]=="arsmagicalegacy:inscription_table"
    assert len(obj["pages"])==6
    assert all(p["type"]=="patchouli:text" and p.get("text") for p in obj["pages"])
    text="\n".join(p["text"] for p in obj["pages"])
    for required in ("mechanics/getting_started","blocks/occulus","blocks/inscription_table",
        "shapes/projectile","components/dig","mechanics/crafting_altar",
        "items/runes","items/spell_parchment"):
        assert required in text,(lang,required)
    assert "creative" in text.lower()
    assert "1." in text and "5." in text
    assert (base/"en_us/entries/mechanics/getting_started.json").exists()
assert "mod_version=1.5.0-restored.68" in (root/"gradle.properties").read_text()
print("PASS CP1 first-spell guide: 2 locales, 6 pages, original spell crafting recipe/altar links and survival warning")
