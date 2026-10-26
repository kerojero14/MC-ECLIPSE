#!/usr/bin/env python3
"""CP1 v0.68: in-game, localized spell-crafting quickstart.

Adds a short independent Patchouli page to the existing Arcane Compendium
instead of changing recipes, bypassing progression or inventing free spells.
Baseline: actual 1.20.1 "getting_started", Inscription Table/Altar entries.
"""
import json
from pathlib import Path
import sys

if len(sys.argv)!=2:
    raise SystemExit("Usage: v068_spell_crafting_quickstart.py arsmagica-upstream")
root=Path(sys.argv[1])
book=root/"src/main/generated/assets/arsmagicalegacy/patchouli_books/arcane_compendium"
en=book/"en_us/entries/mechanics/first_spell.json"
if not (book/"en_us/entries/mechanics/getting_started.json").is_file():
    raise RuntimeError("Ars Magica Legacy Patchouli book layout changed")

def page(text,kind="patchouli:text",**other):
    return {"type":kind,"text":text,**other}

english={
 "category":"arsmagicalegacy:mechanics",
 "icon":"arsmagicalegacy:inscription_table",
 "name":"First Spell: 5 Steps",
 "priority":True,
 "pages":[
  page("$(l:mechanics/getting_started)Before starting$(): Craft the $(l:blocks/occulus)Occulus$(), $(l:blocks/inscription_table)Inscription Table$(), a Book & Quill, and an Arcane Compendium. In survival, craft the Compendium YOURSELF to unlock the Occulus if the server requires that progression. The crafting table recipe must complete; spawning a book via Creative is not the same unlock."),
  page("$(bold)1. Unlock:$() Open the Occulus and unlock a SHAPE and a COMPONENT. For your first spell use $(l:shapes/projectile)Projectile$() + $(l:components/dig)Dig$(). If the skill is locked, gain magic levels and skill points. Never start with a component alone."),
  page("$(bold)2. Inscribe:$() Insert a Book & Quill into the Inscription Table. Drag Projectile into the FIRST shape-group square; drag Dig into the spell grammar/components area. Give the spell a name if desired. Then TAKE THE WRITTEN RECIPE BOOK from the table. This is NOT yet the finished spell."),
  page("$(bold)3. Build:$() Construct the complete $(l:mechanics/crafting_altar)Crafting Altar$() multiblock with Altar Core, pillars, caps and lectern. Match its size/tier to the spell's ingredient and Etherium requirements. Connect real power sources if required. The lower-left magic bars and altar status show if conditions are met."),
  page("$(bold)4. Craft:$() Place the WRITTEN SPELL RECIPE on the altar lectern. Watch the ingredient requested by the altar and throw the items in EXACT order. The sequence starts with a $(l:items/runes)Blank Rune$() and ends with $(l:items/spell_parchment)Spell Parchment$(). Missing Etherium, an invalid frame or the wrong ingredient prevents progress; items are not interchangeable."),
  page("$(bold)5. Cast:$() Collect your new Spell Item, equip it, and use it. On the first cast select an icon/name if the customization GUI appears.$(br2)Still stuck? See $(l:mechanics/getting_started)Getting Started$(), $(l:mechanics/crafting_altar)Crafting Altar$(), and $(l:mechanics/shape_groups)Shape Groups$(). In survival, neither Creative-granted skills nor a mere uninscribed Book & Quill replace the required crafting stages.")
 ]
}
german={
 "category":"arsmagicalegacy:mechanics",
 "icon":"arsmagicalegacy:inscription_table",
 "name":"Erster Zauber: 5 Schritte",
 "priority":True,
 "pages":[
  page("$(l:mechanics/getting_started)Vorbereitung$(): Baue einen $(l:blocks/occulus)Occulus$(), einen $(l:blocks/inscription_table)Inschriftentisch$() und ein Buch mit Feder. Stelle das Arcane Compendium im Survival SELBST am Crafting Table her: Auf manchen Servern wird der Occulus erst dadurch freigeschaltet. Ein Buch aus Creative zaehlt dafuer nicht."),
  page("$(bold)1. Freischalten:$() Oeffne den Occulus. Schalte eine FORM und eine KOMPONENTE frei, zum Beispiel $(l:shapes/projectile)Projektil$() und $(l:components/dig)Abbauen$(). Falls gesperrt: Magie-Level und Skillpunkte sammeln."),
  page("$(bold)2. Rezept schreiben:$() Buch und Feder in den Inschriftentisch legen. Projektil in das ERSTE Formenfeld ziehen, Abbauen in die Komponentenleiste. Namen optional eintragen. Das beschriebene REZEPTBUCH aus dem Tisch nehmen. Das ist noch kein fertiger Zauber!"),
  page("$(bold)3. Altar errichten:$() Den kompletten $(l:mechanics/crafting_altar)Crafting Altar$() mit Altar Core, Rahmen, Saeulen, Kappen und Lesepult aufbauen. Die Stufe und Etheriumversorgung muessen fuer deinen Zauber reichen."),
  page("$(bold)4. Zutaten opfern:$() Das beschriebene Zauberrezept aufs Lesepult legen. Danach die vom Altar angezeigten Gegenstaende EXAKT in der geforderten Reihenfolge hineinwerfen. Beginn ist eine $(l:items/runes)Blank Rune$(), Abschluss ist $(l:items/spell_parchment)Spell Parchment$(). Falsche Zutat, fehlende Energie oder kaputter Altar blockiert."),
  page("$(bold)5. Zauber benutzen:$() Den hergestellten Zauber aufnehmen, in die Hand nehmen und benutzen. Beim ersten Benutzen ggf. Icon und Namen auswaehlen.$(br2)Bei Problemen die Kapitel $(l:mechanics/getting_started)Getting Started$() und $(l:mechanics/crafting_altar)Crafting Altar$() lesen.")
 ]
}
for language,obj in (("en_us",english),("de_de",german)):
    target=book/language/"entries/mechanics/first_spell.json"
    if target.exists():
        raise RuntimeError("CP1 first_spell already exists: "+str(target))
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

props=root/"gradle.properties"
txt=props.read_text(encoding="utf-8")
if txt.count("mod_version=1.5.0-restored.67")!=1:
    raise RuntimeError("v0.68 requires v0.67 baseline")
props.write_text(txt.replace("mod_version=1.5.0-restored.67","mod_version=1.5.0-restored.68"),encoding="utf-8")
print("PASS v0.68: five-page spell-crafting walkthrough in en_us + de_de Arcane Compendium; no gameplay shortcuts")
