#!/usr/bin/env python3
"""CP8 v1.52 – make CP3's Mana/Monster Foci typed and supply the missing
Charge Focus used by real CP5 Calefactor and Arcane Reconstructor logic.

MANA_FOCUS and MONSTER_FOCUS were already registered in CP3 v0.83.
The Charge Focus historic recipe is CFC (glass/Standard Focus/glass).
Original 1.10.2 charge-focus atlas is in this project's source assets.
No duplicate IDs, no extra fake machine, no Forge/CI execution.
"""
from pathlib import Path
import json,sys,base64
if len(sys.argv)!=2:
    raise SystemExit("Usage: v152_cp8_functional_machine_focus.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
item=src/"common/item/EclipseAuxFocusItem.java"
if item.exists():raise RuntimeError("CP8 v1.52 aux focus class collision")
item.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.item.Item;

/** Distinct non-tier AM2 Focus roles, not substitutes for Tier Foci.
 * Machine Focus item IDs are consumed by the pre-existing CP5 machines.
 * MONSTER.matches is reusable by target-sensing Flicker mechanics.
 */
public final class EclipseAuxFocusItem extends Item {
    public enum Kind { MANA, CHARGE, MONSTER }
    private final Kind kind;
    public EclipseAuxFocusItem(Kind kind,Properties props){
        super(props);
        this.kind=kind;
    }
    public Kind kind(){return kind;}
    public boolean matches(Entity target){
        return switch(kind) {
            case MONSTER -> target instanceof Enemy;
            default -> false; // Machine-focused types cannot target entities.
        };
    }
}
""",encoding="utf-8")
p=src/"common/init/AMItems.java"
body=p.read_text(encoding="utf-8")
def replace_one(old,new):
    global body
    if body.count(old)!=1:raise RuntimeError("CP8 v1.52 registry drift "+repr(old))
    body=body.replace(old,new,1)
namespace="com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem"
def entry(name,kind):
    return ('    RegistryObject<'+namespace+'> '+name.upper()
       +' = ITEMS.register("'+name+'", () -> new '+namespace+'('+namespace+'.Kind.'
       +kind+', ITEM_64));')
for name,kind in (("mana_focus","MANA"),("monster_focus","MONSTER")):
    replace_one('    RegistryObject<Item> '+name.upper()+' = registerItem64("'+name+'");',
                entry(name,kind))
# Some earlier incomplete branches already added a Charge Focus; upgrade
# that registry in-place rather than creating a duplicate. Otherwise add.
if "CHARGE_FOCUS =" in body:
    # CP5 can leave differently formatted declarations for one item ID.
    # Only normalize complete, recognizable field declarations.
    lines=body.splitlines(keepends=True)
    candidates=[i for i,line in enumerate(lines) if "CHARGE_FOCUS =" in line]
    for i in candidates:
        line=lines[i].strip()
        if not (line.startswith("RegistryObject<") and
                " CHARGE_FOCUS =" in line and
                '"charge_focus"' in line and
                ("registerItem64(" in line or "ITEMS.register(" in line) and
                line.endswith(";")):
            raise RuntimeError("Unexpected Charge Focus registration: "+repr(line))
    if not candidates:raise RuntimeError("Charge Focus marker without declaration")
    lines[candidates[0]]=entry("charge_focus","CHARGE")+"\n"
    for index in reversed(candidates[1:]):
        del lines[index]
    body="".join(lines)
    print("CP8 normalized",len(candidates),"Charge Focus registrations to one typed item")
else:
    anchor=entry("mana_focus","MANA")
    replace_one(anchor,anchor+"\n"+entry("charge_focus","CHARGE"))
p.write_text(body,encoding="utf-8")

recipe=root/"src/main/generated/data/arsmagicalegacy/recipes/charge_focus.json"
if recipe.exists():
    old=json.loads(recipe.read_text(encoding="utf-8"))
    if old.get("result",{}).get("item")!="arsmagicalegacy:charge_focus":
        raise RuntimeError("CP8 unexpected existing Charge Focus recipe")
else:
    recipe.parent.mkdir(parents=True,exist_ok=True)
    recipe.write_text(json.dumps({
       "type":"minecraft:crafting_shaped",
       "pattern":["CFC"],
       "key":{"C":{"item":"minecraft:glass"},
              "F":{"item":"arsmagicalegacy:standard_focus"}},
       "result":{"item":"arsmagicalegacy:charge_focus"}
    },indent=2)+"\n",encoding="utf-8")

asset=Path(__file__).resolve().parent/"assets/original_focus_machinery_charge.b64"
png=base64.b64decode(asset.read_text(encoding="ascii"))
if not png.startswith(b"\x89PNG\r\n\x1a\n"):
    raise RuntimeError("Original charge texture is not PNG")
texture=root/"src/main/resources/assets/arsmagicalegacy/textures/item/charge_focus.png"
texture.parent.mkdir(parents=True,exist_ok=True)
if not texture.exists():texture.write_bytes(png)
elif texture.read_bytes()!=png:raise RuntimeError("Conflicting charge Focus sprite")
model=root/"src/main/resources/assets/arsmagicalegacy/models/item/charge_focus.json"
model.parent.mkdir(parents=True,exist_ok=True)
model_content={"parent":"minecraft:item/generated",
               "textures":{"layer0":"arsmagicalegacy:item/charge_focus"}}
if not model.exists():model.write_text(json.dumps(model_content,indent=2)+"\n",encoding="utf-8")
elif json.loads(model.read_text(encoding="utf-8"))!=model_content:
    raise RuntimeError("Conflicting Charge Focus model")
for locale,display in (("en_us","Charge Focus"),("de_de","Ladefokus")):
    path=root/"src/main/resources/assets/arsmagicalegacy/lang"/(locale+".json")
    d=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    d["item.arsmagicalegacy.charge_focus"]=display
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

# Existing CP5 Calefactor/Reconstructor code already checks AMItems.CHARGE_FOCUS
# and AMItems.MANA_FOCUS and applies source-derived cost/rate modifiers.
properties=root/"gradle.properties";s=properties.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.151")!=1:raise RuntimeError("CP8 v1.52 needs v1.51")
properties.write_text(s.replace("mod_version=1.5.0-restored.151",
                                "mod_version=1.5.0-restored.152"),encoding="utf-8")
print("CP8 v1.52: typed Mana/Monster Foci and original craftable Charge Focus for CP5 machines; build unverified.")
