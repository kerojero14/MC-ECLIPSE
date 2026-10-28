#!/usr/bin/env python3
"""CP7 v1.43: original Chest/Door crafting patterns, usable sealed/trapdoor
recipes, correct double-high door items, and redstone safety.

Decompiled from user's 1.10.2 AMRecipes:
 Chest "WRW/WVW/WRW" W=plankWood, R=Rune(meta0=white), V=dustVinteum
 Door  "PWP/RRR/PWP" P=witchwoodPlanks, W=magicWall, R=blankRune
 Spell " G /SKS/ L " G=greaterFocus S=standardFocus L=lesserFocus
                       K=Keystone Door.
The THREE Focus tiers aren't registered in the 1.20.1 source yet.
For survival play, a documented temporary replacement recipe uses
Vinteum Block/Purified Vinteum Dust/Vinteum Dust in their respective
tier slots; CP8 replaces that when focus items are registered.
Trapdoor has a port-only fair recipe (no historical one in AMRecipes).
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v143_cp7_original_recipes_door_safety.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def patch(rel,old,new):
 p=src/rel;s=p.read_text(encoding="utf-8")
 if s.count(old)!=1:raise RuntimeError("CP7 v143 drift "+rel+" anchor "+repr(old[:80]))
 p.write_text(s.replace(old,new,1),encoding="utf-8")

# Vanilla doors need DoubleHighBlockItem, not generic BlockItem, otherwise
# the upper block may never be installed in Survival.
patch("common/init/AMItems.java",
'    RegistryObject<BlockItem>                    KEYSTONE_DOOR                   = registerBlockItem64(AMBlocks.KEYSTONE_DOOR);',
'    RegistryObject<BlockItem>                    KEYSTONE_DOOR                   = ITEMS.register("keystone_door", () -> new DoubleHighBlockItem(AMBlocks.KEYSTONE_DOOR.get(), ITEM_64));')
patch("common/init/AMItems.java",
'    RegistryObject<BlockItem>                    SPELL_SEALED_DOOR              = registerBlockItem64(AMBlocks.SPELL_SEALED_DOOR);',
'    RegistryObject<BlockItem>                    SPELL_SEALED_DOOR              = ITEMS.register("spell_sealed_door", () -> new DoubleHighBlockItem(AMBlocks.SPELL_SEALED_DOOR.get(), ITEM_64));')

# Original 1.10.2 SpellSealedDoor.onNeighborBlockChange explicitly does
# nothing; it must not turn on when a redstone pulse touches the door.
patch("common/block/keystone/EclipseSpellSealedDoorBlock.java",
'    @Override public void onRemove(BlockState old,Level level,BlockPos pos,',
'''    /** Historical Spell-Sealed Door is component-activated, NEVER redstone-
     * activated. Vanilla DoorBlock.neighborChanged would bypass the spell.
     */
    @Override public void neighborChanged(BlockState state,Level world,
        BlockPos pos,net.minecraft.world.level.block.Block neighbor,
        BlockPos neighborPos,boolean moving){}

    @Override public void onRemove(BlockState old,Level level,BlockPos pos,''')

recipe=root/"src/main/resources/data/arsmagicalegacy/recipes"
recipe.mkdir(parents=True,exist_ok=True)
def create(name,pattern,keys):
 p=recipe/(name+".json")
 if p.exists():raise RuntimeError("CP7 duplicate recipe "+name)
 p.write_text(json.dumps({
  "type":"minecraft:crafting_shaped",
  "pattern":pattern,
  "key":{k:{"item":v} for k,v in keys.items()},
  "result":{"item":"arsmagicalegacy:"+name,"count":1}
 },indent=2)+"\n",encoding="utf-8")

# Historical source pattern + current equivalent 1.20.1 item IDs.
create("keystone_chest",["WRW","WVW","WRW"],{
 "W":"minecraft:oak_planks", # representative plankWood, cross-planks via tag later
 "R":"arsmagicalegacy:white_rune",
 "V":"arsmagicalegacy:vinteum_dust"
})
create("keystone_door",["PWP","RRR","PWP"],{
 "P":"arsmagicalegacy:witchwood_planks",
 "W":"arsmagicalegacy:magic_wall",
 "R":"arsmagicalegacy:blank_rune"
})
create("spell_sealed_door",[" G ","SKS"," L "],{
 "G":"arsmagicalegacy:vinteum_block", # CP8 pending Greater Focus
 "S":"arsmagicalegacy:purified_vinteum_dust", # CP8 pending Standard Focus
 "L":"arsmagicalegacy:vinteum_dust", # CP8 pending Lesser Focus
 "K":"arsmagicalegacy:keystone_door"
})
create("keystone_trapdoor",["RRR","PWP"],{
 "R":"arsmagicalegacy:blank_rune",
 "P":"arsmagicalegacy:witchwood_planks",
 "W":"arsmagicalegacy:magic_wall"
})

# A real clean single-door replacement will drop only the lower-half
# item, already gated in v137/v139 loot files.
lang=root/"src/main/generated/assets/arsmagicalegacy/lang/en_us.json"
data=json.loads(lang.read_text(encoding="utf-8"))
data["item.arsmagicalegacy.keystone_door"]="Keystone Door"
data["item.arsmagicalegacy.spell_sealed_door"]="Spell-Sealed Door"
data["item.arsmagicalegacy.keystone_trapdoor"]="Keystone Trapdoor"
lang.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
p=root/"gradle.properties";v=p.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.142")!=1:
 raise RuntimeError("CP7 v1.43 requires v1.42")
p.write_text(v.replace("mod_version=1.5.0-restored.142",
                       "mod_version=1.5.0-restored.143"),encoding="utf-8")
print("CP7 v1.43: original chest/door recipes, known-substitution SpellDoor recipe, trapdoor recipe, survival double-height door items, redstone bypass blocked")
