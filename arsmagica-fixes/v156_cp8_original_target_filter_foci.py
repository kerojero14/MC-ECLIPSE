#!/usr/bin/env python3
"""CP8 v1.56 – restore Item/Player/Creature Focus registration and actual
entity-filter predicates from historical Item{Item,Player,Creature}Focus.

The public 1.7.10 recipes use missing or differing symbols; do NOT
invent a survival recipe until verified against the user's 1.10.2 JAR.
Textures temporarily use vanilla sprite references, explicitly not original.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v156_cp8_original_target_filter_foci.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/item/EclipseAuxFocusItem.java"
s=p.read_text(encoding="utf-8")
def patch(old,new):
    global s
    if s.count(old)!=1:raise RuntimeError("CP8 v1.56 focus drift "+repr(old[:85]))
    s=s.replace(old,new,1)
patch("import net.minecraft.world.entity.Entity;","""import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;""")
patch("public enum Kind { MANA, CHARGE, MONSTER }",
      "public enum Kind { MANA, CHARGE, MONSTER, PLAYER, CREATURE, ITEM }")
patch("""    public boolean matches(Entity target){
        return switch(kind) {
            case MONSTER -> target instanceof Enemy;
            default -> false; // Machine-focused types cannot target entities.
        };
    }""",
"""    public boolean matches(Entity target){
        if(target==null || target.isRemoved())return false;
        // Old 1.10.x AM2 ItemFilterFocus subclasses:
        // ItemPlayerFocus -> EntityPlayer
        // ItemCreatureFocus -> EntityCreature
        // ItemItemFocus -> EntityItem
        // ItemMobFocus -> IMob
        // PathfinderMob is the closest 1.20.1 living creature hierarchy.
        return switch(kind) {
            case MONSTER -> target instanceof Enemy;
            case PLAYER -> target instanceof Player;
            case CREATURE -> target instanceof PathfinderMob;
            case ITEM -> target instanceof ItemEntity;
            case MANA, CHARGE -> false;
        };
    }
    public static boolean matches(ItemStack focus,Entity target){
        return !focus.isEmpty()
            && focus.getItem() instanceof EclipseAuxFocusItem item
            && item.matches(target);
    }""")
p.write_text(s,encoding="utf-8")

p=src/"common/init/AMItems.java"
s=p.read_text(encoding="utf-8")
anchor='    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem> MONSTER_FOCUS = ITEMS.register("monster_focus", () -> new com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem(com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem.Kind.MONSTER, ITEM_64));'
if s.count(anchor)!=1:raise RuntimeError("CP8 v1.56 expected v1.52 Monster registry")
namespace="com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseAuxFocusItem"
entries="\n".join(
    '    RegistryObject<'+namespace+'> '+key+' = ITEMS.register("'+name+
    '", () -> new '+namespace+'('+namespace+'.Kind.'+kind+', ITEM_64));'
    for key,name,kind in (
       ("PLAYER_FOCUS","player_focus","PLAYER"),
       ("CREATURE_FOCUS","creature_focus","CREATURE"),
       ("ITEM_FOCUS","item_focus","ITEM")))
s=s.replace(anchor,anchor+"\n"+entries,1)
p.write_text(s,encoding="utf-8")

p=src/"common/init/EclipseOriginalCreativeVisibility.java"
s=p.read_text(encoding="utf-8")
# v1.54 inserts CHARGE_FOCUS immediately after MONSTER_FOCUS in the
# INGREDIENTS section. Later/earlier layers may also list Charge Focus
# elsewhere; anchor the two-line context instead of counting a generic
# CHARGE_FOCUS appearance across the entire Creative file.
anchor=("            event.accept(AMItems.MONSTER_FOCUS);\n"
        "            event.accept(AMItems.CHARGE_FOCUS);")
if s.count(anchor)!=1:
    raise RuntimeError("CP8 v1.56 expected v1.54 adjacent Monster/Charge Focus entries")
s=s.replace(anchor,anchor+"\n"+
    "            event.accept(AMItems.PLAYER_FOCUS);\n"+
    "            event.accept(AMItems.CREATURE_FOCUS);\n"+
    "            event.accept(AMItems.ITEM_FOCUS);",1)
p.write_text(s,encoding="utf-8")

assets=root/"src/main/resources/assets/arsmagicalegacy"
for name,texture in (
    ("player_focus","minecraft:item/name_tag"),
    ("creature_focus","minecraft:item/wheat"),
    ("item_focus","minecraft:item/item_frame")
):
    path=assets/"models/item"/(name+".json")
    if path.exists():
        old=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(old,dict):raise RuntimeError("Invalid preexisting CP8 Focus model "+name)
        print("Replacing baseline CP8 Focus item model:",name)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps({
        "parent":"minecraft:item/generated",
        "textures":{"layer0":texture}
    },indent=2)+"\n",encoding="utf-8")

for lang,labels in (
    ("en_us",{"player_focus":"Player Focus","creature_focus":"Creature Focus","item_focus":"Item Focus"}),
    ("de_de",{"player_focus":"Spielerfokus","creature_focus":"Kreaturenfokus","item_focus":"Gegenstandsfokus"})
):
    path=assets/"lang"/(lang+".json")
    d=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for name,label in labels.items():d["item.arsmagicalegacy."+name]=label
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.155")!=1:
    raise RuntimeError("CP8 v1.56 must follow v1.55")
props.write_text(s.replace("mod_version=1.5.0-restored.155",
                           "mod_version=1.5.0-restored.156"),encoding="utf-8")
print("CP8 v1.56 historical Player/Creature/Item Focus target predicates and Creative entries staged.")
