#!/usr/bin/env python3
"""CP8 v1.51 – integrate existing CP3 Focus items without duplicate registry.
CP3 v0.83 already registers 5 Foci, historical crafting recipes and real
16x16 item sprites, so we upgrade exactly those entries in place. Preserve
original 1.10.2 CP3 greater-focus ingredient (chimerite) pending jar audit;
do NOT overwrite it with older 1.7.10 public-source purified Vinteum.
The CP7 Spell-Sealed Door recipe uses original three focus tiers.
No Java build or GitHub Actions started.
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
if item.exists():
    previous=item.read_text(encoding="utf-8")
    if ("package com.github.minecraftschurlimods.arsmagicalegacy.common.item;"
            not in previous or "class EclipseFocusItem" not in previous):
        raise RuntimeError("Unexpected existing CP8 Focus class content")
    print("Updating pre-existing EclipseFocusItem with CP8 tier implementation")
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

# CP3 already registered the original five item IDs, models and PNG sprites.
# Changing only the constructor preserves saved-world IDs and recipe inputs.
for name,tier in (
    ("lesser_focus","LESSER"),
    ("standard_focus","STANDARD"),
    ("greater_focus","GREATER")
):
    patch("common/init/AMItems.java",
        '    RegistryObject<Item> '+name.upper()+' = registerItem64("'+name+'");',
        '    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem> '
        +name.upper()+' = ITEMS.register("'+name+'", () -> new '
        +'com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem('
        +'com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFocusItem.Tier.'
        +tier+', ITEM_64));')

# Existing CP3 recipe JSON files live under generated data, not resources/data.
# The source-version recipe takes precedence over the older 1.7.10 Github port.
original=root/"src/main/generated/data/arsmagicalegacy/recipes"
for name in ("lesser_focus","standard_focus","greater_focus","mana_focus","monster_focus"):
    path=original/(name+".json")
    if not path.is_file():raise RuntimeError("CP8 missing earlier CP3 Focus recipe "+name)
    data=json.loads(path.read_text(encoding="utf-8"))
    if data.get("result",{}).get("item")!="arsmagicalegacy:"+name:
        raise RuntimeError("CP8 CP3 Focus result mismatch "+name)

assert json.loads((original/"greater_focus.json").read_text(encoding="utf-8"))["key"]["P"]["item"]=="arsmagicalegacy:chimerite"

recipes=root/"src/main/resources/data/arsmagicalegacy/recipes"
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

# Real original item models and pixel sprites were already restored by CP3
# v0.83. Do not replace them with vanilla placeholders or duplicate assets.
assets=root/"src/main/resources/assets/arsmagicalegacy"
for name in ("lesser_focus","standard_focus","greater_focus"):
    if not (assets/"models/item"/(name+".json")).is_file():
        raise RuntimeError("CP8 expected original CP3 item model "+name)
    if not (assets/"textures/item"/(name+".png")).is_file():
        raise RuntimeError("CP8 expected original CP3 original texture "+name)

props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.150")!=1:
    raise RuntimeError("CP8 v1.51 requires CP7 v1.50")
props.write_text(s.replace("mod_version=1.5.0-restored.150",
                           "mod_version=1.5.0-restored.151"),encoding="utf-8")
print("CP8 v1.51 CP3 existing original Focus items upgraded to typed tiers, original art/recipes preserved, Spell-Sealed recipe corrected.")
