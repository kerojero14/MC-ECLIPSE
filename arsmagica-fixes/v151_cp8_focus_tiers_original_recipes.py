#!/usr/bin/env python3
"""CP8 v1.51 – real Focus tier items and original crafting-chain patterns.

Recipes traced to historical AM2 ItemFocusLesser/Standard/Greater.java
on Mithion/ArsMagica2 and the decompiled 1.10.2 Spell-Sealed Door pattern.
Functional focus-item tier semantics are exposed for later machine use.
Textures are clearly temporary vanilla items, NOT claimed original art.
Source-only; no Forge build or GitHub Actions executed.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v151_cp8_focus_tiers_original_recipes.py arsmagica-upstream")
root=Path(sys.argv[1])
java=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(rel,old,new):
    path=java/rel;body=path.read_text(encoding="utf-8")
    if body.count(old)!=1:raise RuntimeError("CP8 v1.51 anchor drift: "+rel+" / "+repr(old[:100]))
    path.write_text(body.replace(old,new,1),encoding="utf-8")

item=java/"common/item/EclipseFocusItem.java"
if item.exists():raise RuntimeError("CP8 Focus class already exists")
item.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** Real AM2 tier Foci: Lesser=0, Standard=1, Greater=2.
 * All tiers are craftable, consumed by actual recipe ingredients, and
 * expose a server-readable level to focus-sensitive machines.
 */
public final class EclipseFocusItem extends Item {
    public enum Tier {
        LESSER(0),STANDARD(1),GREATER(2);
        public final int level;
        Tier(int level){this.level=level;}
    }
    private final Tier tier;
    public EclipseFocusItem(Tier tier,Properties properties){
        super(properties);
        this.tier=tier;
    }
    public Tier getTier(){return tier;}
    public int getFocusLevel(){return tier.level;}
    public static int getFocusLevel(ItemStack stack){
        return stack.getItem() instanceof EclipseFocusItem focus
            ? focus.getFocusLevel() : -1;
    }
}
""",encoding="utf-8")

patch("common/init/AMItems.java",
'    RegistryObject<CrystalWrenchItem>            CRYSTAL_WRENCH                   = ITEMS.register("crystal_wrench", CrystalWrenchItem::new);',
'''    RegistryObject<CrystalWrenchItem>            CRYSTAL_WRENCH                   = ITEMS.register("crystal_wrench", CrystalWrenchItem::new);
    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem> LESSER_FOCUS = ITEMS.register("lesser_focus", () -> new com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem(com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem.Tier.LESSER, ITEM_64));
    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem> STANDARD_FOCUS = ITEMS.register("standard_focus", () -> new com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem(com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem.Tier.STANDARD, ITEM_64));
    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem> GREATER_FOCUS = ITEMS.register("greater_focus", () -> new com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem(com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem.Tier.GREATER, ITEM_64));''')

recipes=root/"src/main/resources/data/arsmagicalegacy/recipes"
def craft(name,pattern,keys):
    p=recipes/(name+".json")
    if p.exists():raise RuntimeError("CP8 recipe collision "+name)
    obj={"type":"minecraft:crafting_shaped","pattern":pattern,
         "key":{k:{"item":v} for k,v in keys.items()},
         "result":{"item":"arsmagicalegacy:"+name,"count":1}}
    p.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
craft("lesser_focus",[" G ","GRG"," G "],{
    "G":"minecraft:gold_nugget","R":"minecraft:glass"})
craft("standard_focus",[" R ","RFR"," R "],{
    "R":"minecraft:redstone","F":"arsmagicalegacy:lesser_focus"})
craft("greater_focus",["A A","PFP","A A"],{
    "A":"arsmagicalegacy:arcane_ash",
    "P":"arsmagicalegacy:purified_vinteum_dust",
    "F":"arsmagicalegacy:standard_focus"})

# Restore the original CP7 Spell-Sealed Door focus ingredient contract;
# preserve the independently reconstructed original shaped pattern.
sealed=recipes/"spell_sealed_door.json"
obj=json.loads(sealed.read_text(encoding="utf-8"))
if obj.get("pattern")!=[" G ","SKS"," L "] or (
    obj.get("key",{}).get("G",{}).get("item")!="arsmagicalegacy:vinteum_block" or
    obj["key"]["S"]["item"]!="arsmagicalegacy:purified_vinteum_dust" or
    obj["key"]["L"]["item"]!="arsmagicalegacy:vinteum_dust"):
    raise RuntimeError("CP8 expected CP7 temporary Spell-Sealed recipe missing")
obj["key"]["G"]={"item":"arsmagicalegacy:greater_focus"}
obj["key"]["S"]={"item":"arsmagicalegacy:standard_focus"}
obj["key"]["L"]={"item":"arsmagicalegacy:lesser_focus"}
sealed.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")

# Strictly temporary vanilla sprites: never present as original AM2 art.
assets=root/"src/main/generated/assets/arsmagicalegacy"
models=assets/"models/item"
models.mkdir(parents=True,exist_ok=True)
for name,texture in (
   ("lesser_focus","minecraft:item/glass"),
   ("standard_focus","minecraft:item/redstone"),
   ("greater_focus","minecraft:item/ender_eye")):
    path=models/(name+".json")
    if path.exists():raise RuntimeError("CP8 Focus model collision "+name)
    path.write_text(json.dumps({
        "parent":"minecraft:item/generated","textures":{"layer0":texture}
    },indent=2)+"\n",encoding="utf-8")

lang=assets/"lang/en_us.json"
obj=json.loads(lang.read_text(encoding="utf-8"))
obj["item.arsmagicalegacy.lesser_focus"]="Lesser Focus"
obj["item.arsmagicalegacy.standard_focus"]="Standard Focus"
obj["item.arsmagicalegacy.greater_focus"]="Greater Focus"
lang.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.150")!=1:
    raise RuntimeError("CP8 v1.51 requires CP7 v1.50")
props.write_text(s.replace("mod_version=1.5.0-restored.150",
                           "mod_version=1.5.0-restored.151"),encoding="utf-8")
print("CP8 v1.51 Foci 0/1/2 and authentic Focus crafting patterns staged; Spell-Sealed recipe corrected, temporary sprites.")
