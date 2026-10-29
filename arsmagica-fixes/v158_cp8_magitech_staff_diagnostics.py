#!/usr/bin/env python3
"""CP8 v1.58 – original Magitech Staff (power-network diagnostic tool).

Historical ItemSpellStaff(-1) Magitech mode inspects nearby power nodes
without casting. Original source recipe: ' GT'/'G G'/'GG ' (T=topaz,
G=gold nuggets). 1.20.1 port reads existing CP4 battery/conduit state
on the authoritative server without changing it or forcing chunks.
No Forge/game execution.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v158_cp8_magitech_staff_diagnostics.py upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
file=src/"common/item/EclipseMagitechStaffItem.java"
if file.exists():raise RuntimeError("Magitech Staff duplicate")
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseEssenceConduitBlockEntity;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;

/** Historical Magitech Staff: server-authoritative Etherium diagnostic
 * for registered CP4 power nodes. Never spends Etherium or loads chunks.
 */
public final class EclipseMagitechStaffItem extends Item {
    public EclipseMagitechStaffItem(){super(new Item.Properties().stacksTo(1));}
    @Override public InteractionResult useOn(UseOnContext context){
        Level level=context.getLevel();
        Player player=context.getPlayer();
        if(player==null)return InteractionResult.PASS;
        var pos=context.getClickedPos();
        // Don't silently load/generate the target's chunk from a tool use.
        if(!level.hasChunkAt(pos))return InteractionResult.FAIL;
        var entity=level.getBlockEntity(pos);
        if(!(entity instanceof EclipseManaBatteryBlockEntity)
           && !(entity instanceof EclipseEssenceConduitBlockEntity))
            return InteractionResult.PASS;
        if(level.isClientSide)return InteractionResult.SUCCESS;
        if(entity instanceof EclipseManaBatteryBlockEntity battery){
            player.displayClientMessage(Component.literal(
                "Etherium "+battery.getTotalStored()+"/"+
                EclipseManaBatteryBlockEntity.CAPACITY+" "+
                battery.getActiveEtheriumType().name()+" | Links "+
                battery.getLinkPositions().size()),false);
            if(player.isShiftKeyDown()){
                player.displayClientMessage(Component.literal(
                    "Redstone input: "+(level.hasNeighborSignal(pos)?"ON":"OFF")),false);
            }
        }else if(entity instanceof EclipseEssenceConduitBlockEntity conduit){
            player.displayClientMessage(Component.literal(
                "Etherium conduit: "+(conduit.mayRelay()?"ACTIVE":"DISABLED")
                +" | loaded network inspection only"),false);
        }
        return InteractionResult.CONSUME;
    }
}
""",encoding="utf-8")

p=src/"common/init/AMItems.java";s=p.read_text(encoding="utf-8")
anchor='    RegistryObject<SpellItem>                    SPELL                            = ITEMS.register("spell", SpellItem::new);'
if s.count(anchor)!=1:raise RuntimeError("CP8 v1.58 original Spell item anchor drift")
added='    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseMagitechStaffItem> SPELL_STAFF_MAGITECH = ITEMS.register("spell_staff_magitech", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseMagitechStaffItem::new);'
if "SPELL_STAFF_MAGITECH" in s:raise RuntimeError("CP8 Magitech staff already registered")
p.write_text(s.replace(anchor,anchor+"\n"+added,1),encoding="utf-8")

p=src/"common/init/EclipseOriginalCreativeVisibility.java"
s=p.read_text(encoding="utf-8")
anchor="            event.accept(AMItems.SPELL_STAFF_GREATER);"
if s.count(anchor)!=1:raise RuntimeError("CP8 Magitech Staff Creative slot drift")
p.write_text(s.replace(anchor,anchor+"\n            event.accept(AMItems.SPELL_STAFF_MAGITECH);",1),encoding="utf-8")

recipe=root/"src/main/generated/data/arsmagicalegacy/recipes/spell_staff_magitech.json"
if recipe.exists():raise RuntimeError("CP8 Magitech recipe collision")
recipe.parent.mkdir(parents=True,exist_ok=True)
recipe.write_text(json.dumps({
    "type":"minecraft:crafting_shaped",
    "pattern":[" GT","G G","GG "],
    "key":{"G":{"item":"minecraft:gold_nugget"},
           "T":{"item":"arsmagicalegacy:topaz"}},
    "result":{"item":"arsmagicalegacy:spell_staff_magitech"}
},indent=2)+"\n",encoding="utf-8")

assets=root/"src/main/resources/assets/arsmagicalegacy"
model=assets/"models/item/spell_staff_magitech.json"
model.parent.mkdir(parents=True,exist_ok=True)
if model.exists():raise RuntimeError("CP8 Magitech model collision")
# Texture placeholder until original 1.10.2 staff atlas is ported.
model.write_text(json.dumps({
  "parent":"minecraft:item/handheld",
  "textures":{"layer0":"minecraft:item/blaze_rod"}
},indent=2)+"\n",encoding="utf-8")
for locale,name in (("en_us","Magitech Staff"),("de_de","Magitech-Stab")):
    path=assets/"lang"/(locale+".json")
    data=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    data["item.arsmagicalegacy.spell_staff_magitech"]=name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.157")!=1:
    raise RuntimeError("CP8 v1.58 must follow v1.57")
props.write_text(s.replace("mod_version=1.5.0-restored.157",
                           "mod_version=1.5.0-restored.158"),encoding="utf-8")
print("CP8 v1.58 real Magitech Staff diagnostic and historical recipe staged; no runtime test.")
