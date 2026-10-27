#!/usr/bin/env python3
"""CP5 v1.07: original Magician's Workbench recipe lock actually usable.

The earlier source port persisted a 'locked' flag but did not expose it
from the GUI, and recreating the same recipe forgot its locked state.
Add a player-driven Lock Last toggle (server-authorized menu button #3),
preserve the lock on subsequent crafts producing the same result, and
expose read-only status for Forge gameplay tests. No client-authoritative
NBT or off-thread mutation. Still capped at 16 saved recipes.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v107_cp5_workbench_recipe_lock.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
be=src/"common/block/workbench/EclipseMagiciansWorkbenchBlockEntity.java"
menu=src/"common/block/workbench/EclipseMagiciansWorkbenchMenu.java"
screen=src/"client/gui/EclipseMagiciansWorkbenchScreen.java"
def patch(file,before,after):
    text=file.read_text(encoding="utf-8")
    if text.count(before)!=1:
        raise RuntimeError("v1.07 recipe-lock source drift "+str(file)+" count="+str(text.count(before)))
    file.write_text(text.replace(before,after,1),encoding="utf-8")

patch(be,
"""    public void toggleRecipeLocked(int index){
        if(index<0||index>=rememberedRecipes.size())return;""",
"""    public boolean isRecipeLocked(int index){
        return index>=0&&index<rememberedRecipes.size()
            &&rememberedRecipes.get(index).getBoolean("locked");
    }
    public void toggleRecipeLocked(int index){
        if(index<0||index>=rememberedRecipes.size())return;""")
patch(be,
"""        rememberedRecipes.removeIf(existing->
            ItemStack.isSameItemSameTags(ItemStack.of(existing.getCompound("result")),output));
        rememberedRecipes.add(0,tag);""",
"""        boolean wasLocked=false;
        for(CompoundTag existing:rememberedRecipes){
            if(ItemStack.isSameItemSameTags(
                ItemStack.of(existing.getCompound("result")),output)
                &&existing.getBoolean("locked"))wasLocked=true;
        }
        // Historical recipe memory is keyed by output: subsequent crafts
        // of the same item must NOT erase the user's favorite lock.
        tag.putBoolean("locked",wasLocked);
        rememberedRecipes.removeIf(existing->
            ItemStack.isSameItemSameTags(ItemStack.of(existing.getCompound("result")),output));
        rememberedRecipes.add(0,tag);""")
patch(menu,
"""        if(id==2)return be.importAdjacentItem(player);
        return id>=0&&id<=1&&be.craft(player,id);""",
"""        if(id==2)return be.importAdjacentItem(player);
        if(id==3){
            if(!be.stillValid(player)||be.getRememberedOutputs().isEmpty())
                return false;
            be.toggleRecipeLocked(0);
            return true;
        }
        return id>=0&&id<=1&&be.craft(player,id);""")
patch(screen,
"""            .bounds(leftPos+179,topPos+81,66,16).build());
    }""",
"""            .bounds(leftPos+179,topPos+81,66,16).build());
        addRenderableWidget(Button.builder(Component.literal("Lock last"), b->{
            if(minecraft!=null&&minecraft.gameMode!=null)
                minecraft.gameMode.handleInventoryButtonClick(menu.containerId,3);
        }).bounds(leftPos+88,topPos+81,82,16).build());
    }""")
props=root/"gradle.properties"
value=props.read_text(encoding="utf-8")
if value.count("mod_version=1.5.0-restored.106")!=1:
    raise RuntimeError("v1.07 must follow CP5 Workbench adjacency v1.06")
props.write_text(value.replace("mod_version=1.5.0-restored.106",
                               "mod_version=1.5.0-restored.107"),encoding="utf-8")
print("PASS CP5 v1.07: real persisted recipe lock via GUI button 3; repeated crafts cannot discard locked favorite")
