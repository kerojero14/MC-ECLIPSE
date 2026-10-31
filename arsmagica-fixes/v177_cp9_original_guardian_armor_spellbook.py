#!/usr/bin/env python3
"""CP9 v1.77 – original four equippable Guardian armors and real Arcane
Guardian Spellbook subtype. The armor items use actual equipment slots and
Forge/vanilla armor protection, not dummy Item instances. Original 1.7.x
non-equipment bonuses may reside in ArmorEventHandler and remain CP11
parity work. Air Sled entity is CP12 and NOT fabricated here.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v177_cp9_original_guardian_armor_spellbook.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def create(rel,body):
 p=src/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():raise RuntimeError("CP9 Guardian Armor duplicate "+rel)
 p.write_text(body,encoding="utf-8")
def patch(rel,old,new):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP9 Armor anchor "+rel+" "+repr(old[:100]))
 p.write_text(s.replace(old,new,1),encoding="utf-8")
create("common/item/EclipseGuardianArmorItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterials;
import net.minecraft.world.item.Rarity;

/** Original Guardian equipment pieces at their original slots:
 * Fire Ears = head, Earth Armor = chest, Water Orbs = legs, Ender Boots
 * = feet. Extra historical global armor effects belong to CP11.
 */
public final class EclipseGuardianArmorItem extends ArmorItem {
    public enum Kind { FIRE_EARS, EARTH_ARMOR, WATER_ORBS, ENDER_BOOTS }
    private final Kind kind;
    private static Type slot(Kind kind){
        return switch(kind){
            case FIRE_EARS -> Type.HELMET;
            case EARTH_ARMOR -> Type.CHESTPLATE;
            case WATER_ORBS -> Type.LEGGINGS;
            case ENDER_BOOTS -> Type.BOOTS;
        };
    }
    public EclipseGuardianArmorItem(Kind kind){
        super(kind==Kind.EARTH_ARMOR?ArmorMaterials.NETHERITE:ArmorMaterials.GOLD,
            slot(kind),new Properties().stacksTo(1).rarity(Rarity.EPIC));
        this.kind=kind;
    }
    public Kind kind(){return kind;}
}
""")
create("common/item/EclipseArcaneGuardianSpellbookItem.java",r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.common.item.spellbook.SpellBookItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;

/** Retains the real 40-slot SpellBookItem inventory/casting/menu code.
 * Original Arcane Guardian spellbook is the epic, non-reenchantable
 * guardian-specific subtype, not an inert item named "Spellbook".
 */
public final class EclipseArcaneGuardianSpellbookItem extends SpellBookItem {
    public EclipseArcaneGuardianSpellbookItem(){super();}
    @Override public Rarity getRarity(ItemStack stack){return Rarity.EPIC;}
    @Override public boolean isEnchantable(ItemStack stack){return false;}
}
""")
p=src/"common/init/AMItems.java";s=p.read_text(encoding="utf-8")
anchor='    RegistryObject<SpellItem>                    SPELL                            = ITEMS.register("spell", SpellItem::new);'
if s.count(anchor)!=1:raise RuntimeError("CP9 Armor AMItems anchor drift")
namespace="com.github.minecraftschurlimods.arsmagicalegacy.common.item."
items=[]
for reg,name,kind in (
    ("FIRE_EARS","fire_ears","FIRE_EARS"),
    ("EARTH_ARMOR","earth_armor","EARTH_ARMOR"),
    ("WATER_ORBS","water_orbs","WATER_ORBS"),
    ("ENDER_BOOTS","ender_boots","ENDER_BOOTS")
):
 items.append('    RegistryObject<'+namespace+'EclipseGuardianArmorItem> '+reg+
   ' = ITEMS.register("'+name+'", () -> new '+namespace+
   'EclipseGuardianArmorItem('+namespace+'EclipseGuardianArmorItem.Kind.'+kind+'));')
items.append('    RegistryObject<'+namespace+'EclipseArcaneGuardianSpellbookItem> ARCANE_GUARDIAN_SPELLBOOK = ITEMS.register("arcane_guardian_spellbook", '+namespace+'EclipseArcaneGuardianSpellbookItem::new);')
p.write_text(s.replace(anchor,anchor+"\n"+"\n".join(items),1),encoding="utf-8")

patch("common/init/EclipseOriginalCreativeVisibility.java",
 "            event.accept(AMItems.WINTER_ARM);",
 "            event.accept(AMItems.WINTER_ARM);\n"+"\n".join(
 "            event.accept(AMItems."+r+");" for r in
 ("FIRE_EARS","EARTH_ARMOR","WATER_ORBS","ENDER_BOOTS","ARCANE_GUARDIAN_SPELLBOOK")))

assets=root/"src/main/resources/assets/arsmagicalegacy"
for item,en,de,texture in (
 ("fire_ears","Fire Guardian Ears","Feuerwächter-Ohren","minecraft:item/golden_helmet"),
 ("earth_armor","Earth Guardian Armor","Erdwächter-Rüstung","minecraft:item/netherite_chestplate"),
 ("water_orbs","Water Guardian Orbs","Wasserwächter-Kugeln","minecraft:item/heart_of_the_sea"),
 ("ender_boots","Ender Guardian Boots","Enderwächter-Stiefel","minecraft:item/diamond_boots"),
 ("arcane_guardian_spellbook","Arcane Guardian Spellbook","Arkanwächter-Zauberbuch","minecraft:item/enchanted_book")
):
 m=assets/"models/item"/(item+".json")
 m.parent.mkdir(parents=True,exist_ok=True)
 if m.exists():
  # Preserve valid existing model artwork rather than writing a temporary
  # vanilla preview on top of an earlier restoration layer.
  old_model=json.loads(m.read_text(encoding="utf-8"))
  if not isinstance(old_model,dict) or not isinstance(old_model.get("parent"),str):
   raise RuntimeError("CP9 invalid existing Guardian armor model "+item)
  print("CP9 preserved existing Guardian armor model:",item)
 else:
  m.write_text(json.dumps({
   "parent":"minecraft:item/generated","textures":{"layer0":texture}
  },indent=2)+"\n",encoding="utf-8")
 for lang,label in (("en_us",en),("de_de",de)):
    p=assets/"lang"/(lang+".json")
    doc=json.loads(p.read_text(encoding="utf-8"))
    doc["item.arsmagicalegacy."+item]=label
    p.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.176")!=1:raise RuntimeError("CP9 v1.77 follows v1.76")
props.write_text(s.replace("mod_version=1.5.0-restored.176","mod_version=1.5.0-restored.177"),encoding="utf-8")
print("CP9 v1.77 four real wearable Guardian armor items plus functional epic Arcane Spellbook staged (original armor effects CP11)")
