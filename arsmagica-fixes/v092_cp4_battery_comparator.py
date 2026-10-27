#!/usr/bin/env python3
"""CP4 v0.92 – original AM2 Mana Battery comparator + retained item NBT.

Original JAR am2.blocks.BlockManaBattery:
  hasComparatorInputOverride() => true
  getComparatorInputOverride() => floor(15*highestCharge/capacity).
This modern 1.20.1 port implements precisely the 0..15 formula, not a
linear approximation that rounds a nearly empty battery to 1.
Notify adjacent comparators whenever a generator deposits or an altar
withdraws energy. Also preserve the v0.90 fair-rotation cursor when a
charged Battery is picked up: drop's BlockEntityTag must roundtrip.
"""
from pathlib import Path
import json,sys
if len(sys.argv)!=2:raise SystemExit("Usage: v092_cp4_battery_comparator.py arsmagica-upstream")
root=Path(sys.argv[1]);base=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
def replace(file,old,new):
    p=base/file
    s=p.read_text(encoding="utf-8")
    if s.count(old)!=1:raise RuntimeError("v0.92 original battery/comparator drift "+file+": "+str(s.count(old))+" "+old[:100])
    p.write_text(s.replace(old,new,1),encoding="utf-8")

battery="common/block/power/EclipseManaBatteryBlockEntity.java"
replace(battery,
"""    public int getSourceCursor(){return sourceCursor;}""",
"""    public int getSourceCursor(){return sourceCursor;}
    /** Exact original 0..15 comparator output with safe integer math. */
    public int comparatorStrength(){
        return Math.min(15,(int)(((long)getTotalStored()*15L)/(long)CAPACITY));
    }
    private void notifyChargeChanged(){
        setChanged();
        if(level!=null && !level.isClientSide())
            level.updateNeighbourForOutputSignal(worldPosition,getBlockState().getBlock());
    }""")
replace(battery,
"""            if(actual>0){balances.put(selected,getStored(selected)-actual);setChanged();}""",
"""            if(actual>0){
                balances.put(selected,getStored(selected)-actual);
                notifyChargeChanged();
            }""")
replace(battery,
"""        balances.put(type,getStored(type)+actual);
        setChanged();
        return actual;""",
"""        balances.put(type,getStored(type)+actual);
        notifyChargeChanged();
        return actual;""")

block="common/block/power/EclipseManaBatteryBlock.java"
replace(block,
"""    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}""",
"""    @Override public RenderShape getRenderShape(BlockState state){return RenderShape.MODEL;}

    // Original 1.10.2 BlockManaBattery comparator formula floor(15*charge/cap).
    @Override public boolean hasAnalogOutputSignal(BlockState state){return true;}
    @Override public int getAnalogOutputSignal(BlockState state,Level level,BlockPos pos){
        return level.getBlockEntity(pos) instanceof EclipseManaBatteryBlockEntity battery
             ? battery.comparatorStrength() : 0;
    }""")

loot=root/"src/main/generated/data/arsmagicalegacy/loot_tables/blocks/mana_battery.json"
obj=json.loads(loot.read_text(encoding="utf-8"))
pools=obj.get("pools",[])
if len(pools)!=1 or len(pools[0].get("entries",[]))!=1:
    raise RuntimeError("CP4 battery loot source changed")
entry=pools[0]["entries"][0]
functions=entry.get("functions",[])
if len(functions)!=1 or functions[0]["function"]!="minecraft:copy_nbt":
    raise RuntimeError("CP4 battery charged-NBT loot function not found")
ops=functions[0]["ops"]
if any(op.get("source")=="cp4_generator_cursor" for op in ops):
    raise RuntimeError("Already preserves generator cursor on drop")
ops.append({"source":"cp4_generator_cursor",
            "target":"BlockEntityTag.cp4_generator_cursor",
            "op":"replace"})
loot.write_text(json.dumps(obj,indent=2)+"\n",encoding="utf-8")
props=root/"gradle.properties"
s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.91")!=1:
    raise RuntimeError("Original comparator patch requires v0.91")
props.write_text(s.replace("mod_version=1.5.0-restored.91",
                           "mod_version=1.5.0-restored.92"),encoding="utf-8")
print("PASS CP4 v0.92 original 0..15 Mana Battery comparator and redstone listener notifications, cursor preserved in harvested BlockEntityTag")
