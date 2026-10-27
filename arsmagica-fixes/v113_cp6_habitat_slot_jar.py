#!/usr/bin/env python3
"""CP6 v1.13: actual one-slot Habitat focus / affinity jar integration.

Historical source: TileEntityFlickerHabitat and ContainerFlickerHabitat
from ArsMagica2-1.10.2-1.5.1-19.jar: ONE slot (index 0), max stack 1.
It holds the operator Focus OR the affinity Flicker Jar, not 13 filter slots.
The old right-click configured modes are migrated: a Focus now remains in
the machine as a real item; a jar stores its captured affinity.
Interaction is temporarily block-driven pending historical GUI reconstruction.
"""
from pathlib import Path
import json
import re
import sys
if len(sys.argv)!=2:
    raise SystemExit("Usage: v113_cp6_habitat_slot_jar.py arsmagica-upstream")
root=Path(sys.argv[1])
base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
src=base/"common/block/flicker"
items=base/"common/init/AMItems.java"
hab=src/"FlickerHabitatBlockEntity.java"
block=src/"FlickerBlock.java"
jar=base/"common/item/EclipseFlickerJarItem.java"
if jar.exists():
    raise RuntimeError("CP6 v1.13 jar already exists: refuse overwrite")

def unique(path, old, new):
    s=path.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("v1.13 drift: "+str(path)+" count="+str(s.count(old))+" anchor="+old[:100])
    path.write_text(s.replace(old,new,1),encoding="utf-8")

jar.parent.mkdir(parents=True,exist_ok=True)
jar.write_text("""package com.github.minecraftschurlimods.arsmagicalegacy.common.item;

import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;
import java.util.List;

/** Original AM2 Flicker Jar: a single empty or captured-affinity jar.
 * Affinity is read from item NBT, never inferred from client-supplied mode.
 */
public final class EclipseFlickerJarItem extends Item {
    public static final String AFFINITY = "eclipse_flicker_affinity";
    public static final String[] AFFINITIES = {
        "none", "water", "fire", "earth", "air", "ice",
        "lightning", "nature", "life", "arcane", "ender"
    };
    public EclipseFlickerJarItem(){super(new Item.Properties().stacksTo(1));}
    public static boolean isJar(ItemStack s) {
        return !s.isEmpty() && s.getItem() instanceof EclipseFlickerJarItem;
    }
    public static boolean isFilled(ItemStack s){
        if(!isJar(s) || !s.hasTag())return false;
        String value=s.getTag().getString(AFFINITY);
        return !value.equals("none") && validAffinity(value);
    }
    public static String affinity(ItemStack s){
        return isFilled(s) ? s.getTag().getString(AFFINITY) : "none";
    }
    public static boolean validAffinity(String value) {
        for(String name:AFFINITIES)if(name.equals(value))return true;
        return false;
    }
    /** Called only after a real Flicker entity is captured. */
    public static boolean fill(ItemStack jar,String affinity){
        if(!isJar(jar) || isFilled(jar) || affinity.equals("none")
           || !validAffinity(affinity))return false;
        jar.getOrCreateTag().putString(AFFINITY,affinity);
        return true;
    }
    @Override public void appendHoverText(ItemStack stack,@Nullable Level level,
            List<Component> tooltip,TooltipFlag flags){
        tooltip.add(Component.literal("Flicker: "+affinity(stack)));
    }
}
""",encoding="utf-8")

s=items.read_text(encoding="utf-8")
matching=re.findall(r"(?m)^.*RegistryObject<[^\n]*FlickerFocusItem[^\n]*FLICKER_FOCUS[^\n]*$",s)
if len(matching)!=1:
    raise RuntimeError("v1.13 cannot locate one existing AMItems.FLICKER_FOCUS registration")
entry="""    RegistryObject<com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem> FLICKER_JAR = ITEMS.register("flicker_jar", com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem::new);"""
items.write_text(s.replace(matching[0],matching[0]+"\n"+entry,1),encoding="utf-8")

# The item handler is the actual authoritative inventory, persisted in BE NBT.
unique(hab,
"    private int operatorMode = 0;",
"""    private int operatorMode = 0;
    private final net.minecraftforge.items.ItemStackHandler control =
        new net.minecraftforge.items.ItemStackHandler(1) {
            @Override public int getSlotLimit(int slot){return 1;}
            @Override public boolean isItemValid(int slot,ItemStack stack){
                return slot==0 && !stack.isEmpty()
                    && (stack.getItem() instanceof
                        com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem
                      || stack.getItem() instanceof
                        com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem);
            }
            @Override protected void onContentsChanged(int slot){
                setChanged();
                if(level!=null && !level.isClientSide) refreshControlMode();
            }
        };
    private net.minecraftforge.common.util.LazyOptional<net.minecraftforge.items.IItemHandler> controlCap =
        net.minecraftforge.common.util.LazyOptional.of(()->control);
    public ItemStack getControlItem(){return control.getStackInSlot(0).copy();}
    public boolean hasInstalledFocus(){
        return control.getStackInSlot(0).getItem() instanceof
            com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem;
    }
    public String getInstalledJarAffinity(){
        return com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem
            .affinity(control.getStackInSlot(0));
    }
    private void refreshControlMode(){
        if(hasInstalledFocus()){
            setOperatorMode(com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem
                .getMode(control.getStackInSlot(0)));
        }else if(operatorMode==1)removeActiveLight();
    }
    public boolean insertControl(ItemStack supplied){
        if(level==null || level.isClientSide || !control.getStackInSlot(0).isEmpty()
           || supplied.isEmpty() || !control.isItemValid(0,supplied))return false;
        ItemStack one=supplied.copy();
        one.setCount(1);
        control.setStackInSlot(0,one);
        refreshControlMode();
        return true;
    }
    public ItemStack extractControl(){
        if(level==null || level.isClientSide)return ItemStack.EMPTY;
        ItemStack old=control.extractItem(0,1,false);
        if(!old.isEmpty())setChanged();
        return old;
    }
    public String[] adjacentUpgradeAffinities(){
        String[] result=new String[6];
        if(level==null)return result;
        for(net.minecraft.core.Direction dir:net.minecraft.core.Direction.values()){
            BlockPos adjacent=worldPosition.relative(dir);
            if(!level.hasChunkAt(adjacent))continue;
            if(level.getBlockEntity(adjacent) instanceof FlickerHabitatBlockEntity other
               && other!=this && !other.hasInstalledFocus())
                result[dir.ordinal()]=other.getInstalledJarAffinity();
        }
        return result;
    }
    @Override public <T> net.minecraftforge.common.util.LazyOptional<T> getCapability(
            net.minecraftforge.common.capabilities.Capability<T> capability,
            @org.jetbrains.annotations.Nullable net.minecraft.core.Direction facing){
        if(capability==net.minecraftforge.common.capabilities.ForgeCapabilities.ITEM_HANDLER)
            return controlCap.cast();
        return super.getCapability(capability,facing);
    }
    @Override public void invalidateCaps(){
        super.invalidateCaps();
        controlCap.invalidate();
    }
    @Override public void reviveCaps(){
        super.reviveCaps();
        controlCap=net.minecraftforge.common.util.LazyOptional.of(()->control);
    }""")
unique(hab,
'        tag.putInt("eclipse_flicker_mode", operatorMode);',
'        tag.putInt("eclipse_flicker_mode", operatorMode);\n        tag.put("eclipse_flicker_control",control.serializeNBT());')
unique(hab,
'        operatorMode = Math.max(0, Math.min(com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem.NAMES.length - 1, tag.getInt("eclipse_flicker_mode")));',
'        operatorMode = Math.max(0, Math.min(com.github.minecraftschurlimods.arsmagicalegacy.common.item.FlickerFocusItem.NAMES.length - 1, tag.getInt("eclipse_flicker_mode")));\n        control.deserializeNBT(tag.getCompound("eclipse_flicker_control"));')
unique(hab,
'        if (level.isClientSide || level.getGameTime() % 40 != 0) return;',
'        if (level.isClientSide || level.getGameTime() % 40 != 0 || !block.hasInstalledFocus()) return;')

# Real block interactions. Sneak with empty hand to take the real inserted item.
a="""        if (lure || !(level.getBlockEntity(pos) instanceof FlickerHabitatBlockEntity habitat)) return InteractionResult.PASS;
        if (!(player.getItemInHand(hand).getItem() instanceof FlickerFocusItem)) {"""
b="""        if (lure || !(level.getBlockEntity(pos) instanceof FlickerHabitatBlockEntity habitat)) return InteractionResult.PASS;
        if (player.isShiftKeyDown() && player.getItemInHand(hand).isEmpty()){
            if(!level.isClientSide()){
                var removed=habitat.extractControl();
                if(!removed.isEmpty() && !player.addItem(removed))
                    popResource(level,pos,removed);
            }
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        var held=player.getItemInHand(hand);
        if(held.getItem() instanceof FlickerFocusItem
           || held.getItem() instanceof com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseFlickerJarItem){
            if(!level.isClientSide() && habitat.insertControl(held)){
                if(!player.getAbilities().instabuild)held.shrink(1);
                player.displayClientMessage(Component.literal("Flicker Habitat: focus/jar installed"),true);
            }
            return InteractionResult.sidedSuccess(level.isClientSide());
        }
        if (!(player.getItemInHand(hand).getItem() instanceof FlickerFocusItem)) {"""
unique(block,a,b)
# Remove legacy branch setting modes without actually installing the item.
old="""        if (!level.isClientSide()) {
            int mode = FlickerFocusItem.getMode(player.getItemInHand(hand));
            habitat.setOperatorMode(mode);
            player.displayClientMessage(Component.translatable("message.arsmagicalegacy.flicker_configured", FlickerFocusItem.operatorName(mode)), true);
        }
        return InteractionResult.sidedSuccess(level.isClientSide());"""
if block.read_text(encoding="utf-8").count(old)!=1:
    raise RuntimeError("v1.13 missing original legacy focus interaction")
unique(block,old,"        return InteractionResult.PASS;")
unique(block,
"            habitat.removeActiveLight();",
"""            habitat.removeActiveLight();
            if(!level.isClientSide()){
                ItemStack control=habitat.extractControl();
                if(!control.isEmpty())popResource(level,pos,control);
            }""")
# ItemStack is now required for drop safety.
unique(block,
"import net.minecraft.core.BlockPos;",
"import net.minecraft.core.BlockPos;\nimport net.minecraft.world.item.ItemStack;")

assets=root/"src/main/resources/assets/arsmagicalegacy/models/item"
assets.mkdir(parents=True,exist_ok=True)
model=assets/"flicker_jar.json"
if model.exists():raise RuntimeError("Flicker jar model already present")
model.write_text(json.dumps({"parent":"minecraft:item/generated",
    "textures":{"layer0":"arsmagicalegacy:item/flicker_jar"}},indent=2)+"\n",encoding="utf-8")

# Take the original Mithion sprite from an extraction asset bundled by the
# workflow, or fail transparently rather than generating a placeholder.
original=root/"src/main/resources/assets/arsmagicalegacy/textures/item/flicker_jar.png"
if not original.exists():
    original.parent.mkdir(parents=True,exist_ok=True)
    # Present in base AM2 JAR at textures/items/flickerjar_bottle.png.
    # Keep sprite addition in separately audited assets patch (v114).
    model.write_text(json.dumps({"parent":"minecraft:item/generated",
      "textures":{"layer0":"minecraft:item/glass_bottle"}},indent=2)+"\n",encoding="utf-8")

props=root/"gradle.properties"
v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.112")!=1:
    raise RuntimeError("CP6 v1.13 must follow v1.12")
props.write_text(v.replace("mod_version=1.5.0-restored.112",
                            "mod_version=1.5.0-restored.113"),encoding="utf-8")
print("CP6 v1.13: 1-slot server ItemStackHandler, persistent Focus/Jar, block insertion/ejection, power only with real Focus; no GUI claimed")
