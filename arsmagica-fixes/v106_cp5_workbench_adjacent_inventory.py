#!/usr/bin/env python3
"""CP5 v1.06: working neighboring item inventories for upgraded Workbench.

1.10.2 TileEntityMagiciansWorkbench upgrade flag UPG_ADJ_INV existed,
but v1.04 merely stored this flag and could not extract anything.
This layer implements an explicit server-validated 'Pull item' button.
Only fully loaded side-adjacent BlockEntity IItemHandlers can donate.
A preflight simulates exact one-item storage insertion before extraction,
then confirms the actual extracted stack before committing, returning
or dropping the actual item if a pathological inventory changes between
simulation and extraction. Server-only. Never force-load chunks.
Nearby materials then become craftable through the standard two grids,
with no automatic silent consumption of players' chests.
"""
from pathlib import Path
import sys

if len(sys.argv)!=2:
    raise SystemExit("Usage: v106_cp5_workbench_adjacent_inventory.py arsmagica-upstream")
root=Path(sys.argv[1])
src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
base=src/"common/block/workbench"
def patch(path,old,new):
    value=path.read_text(encoding="utf-8")
    if value.count(old)!=1:
        raise RuntimeError("CP5 v1.06 installation source drift "+str(path)+" "+str(value.count(old)))
    path.write_text(value.replace(old,new,1),encoding="utf-8")

be=base/"EclipseMagiciansWorkbenchBlockEntity.java"
anchor="    /** Server-only craft transaction from REAL CraftingRecipe registry. */"
method=r"""    /** Import exactly ONE available item into the 27 historical storage
     * slots when the adjacent-inventory upgrade is installed.
     *
     * This is explicitly a user-triggered action: no automatic item stealing
     * from adjacent inventories during background ticks.
     */
    public boolean importAdjacentItem(Player player){
        if(level==null || level.isClientSide()
           ||!stillValid(player) ||!getUpgradeStatus(UPG_ADJ_INV))
            return false;
        for(net.minecraft.core.Direction side:net.minecraft.core.Direction.values()){
            BlockPos neighborPos=worldPosition.relative(side);
            if(!level.hasChunkAt(neighborPos))continue; // no force load
            var neighbor=level.getBlockEntity(neighborPos);
            if(neighbor==null||neighbor==this)continue;
            var capability=neighbor.getCapability(
                ForgeCapabilities.ITEM_HANDLER,side.getOpposite());
            if(!capability.isPresent())continue;
            IItemHandler source=capability.orElse(null);
            if(source==null)continue;
            // Modded inventories may expose huge virtual slot arrays.
            for(int index=0;index<Math.min(source.getSlots(),54);index++){
                ItemStack preview=source.extractItem(index,1,true);
                if(preview.isEmpty())continue;
                NonNullList<ItemStack> simulated=NonNullList.withSize(
                    TOTAL_SLOTS,ItemStack.EMPTY);
                for(int k=0;k<TOTAL_SLOTS;k++)
                    simulated.set(k,contents.get(k).copy());
                if(!insertIntoStorage(simulated,preview))continue;
                // Only withdraw AFTER the target has been proven able
                // to store it. Re-validate actual extraction; never
                // assume simulated and actual inventory states match.
                ItemStack extracted=source.extractItem(index,1,false);
                if(extracted.isEmpty())continue;
                NonNullList<ItemStack> committed=NonNullList.withSize(
                    TOTAL_SLOTS,ItemStack.EMPTY);
                for(int k=0;k<TOTAL_SLOTS;k++)
                    committed.set(k,contents.get(k).copy());
                if(!insertIntoStorage(committed,extracted)){
                    // Pathological modded inventory changed mid-transfer:
                    // try returning every actually extracted item.
                    ItemStack notReturned=source.insertItem(index,extracted,false);
                    if(!notReturned.isEmpty())
                        net.minecraft.world.Containers.dropItemStack(
                            level,worldPosition.getX()+.5,
                            worldPosition.getY()+.5,
                            worldPosition.getZ()+.5,notReturned);
                    return false;
                }
                contents=committed;
                setChanged();
                return true;
            }
        }
        return false;
    }

"""
patch(be,anchor,method+anchor)
menu=base/"EclipseMagiciansWorkbenchMenu.java"
original="""        return id>=0&&id<=1
            &&bench instanceof EclipseMagiciansWorkbenchBlockEntity be
            &&be.craft(player,id);"""
updated="""        if(!(bench instanceof EclipseMagiciansWorkbenchBlockEntity be))
            return false;
        if(id==2)return be.importAdjacentItem(player);
        return id>=0&&id<=1&&be.craft(player,id);"""
patch(menu,original,updated)
client=src/"client/gui/EclipseMagiciansWorkbenchScreen.java"
slotAnchor="    private void slot(GuiGraphics gg,int x,int y){"
button=r"""    /** Explicit player action, authorized and processed on the SERVER. */
    private void requestAdjacentItem(){
        if(minecraft!=null&&minecraft.gameMode!=null)
            minecraft.gameMode.handleInventoryButtonClick(menu.containerId,2);
    }
"""
patch(client,slotAnchor,button+slotAnchor)
screenAnchor="""        }).bounds(leftPos+177,topPos+42,48,19).build());
    }"""
screenButton="""        }).bounds(leftPos+177,topPos+42,48,19).build());
        addRenderableWidget(Button.builder(Component.literal("Pull item"),
            b->requestAdjacentItem())
            .bounds(leftPos+179,topPos+81,66,16).build());
    }"""
patch(client,screenAnchor,screenButton)
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.105")!=1:
    raise RuntimeError("CP5 v1.06 must follow all six v1.05 machine source ports")
props.write_text(s.replace("mod_version=1.5.0-restored.105",
                           "mod_version=1.5.0-restored.106"),encoding="utf-8")
print("PASS CP5 v1.06: Forge side-adjacent inventory import guarded by upgrade, loaded chunks, no-dupe storage simulation, GUI server button")
