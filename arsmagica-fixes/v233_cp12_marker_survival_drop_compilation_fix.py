#!/usr/bin/env python3
"""CP12 v2.33 – fix 1.20.1 Block#getDrops STATIC API mismatch
and preserve all 9 marker types with vanilla loot-table copy_state.

The earlier v226 source mistakenly used an instance @Override getDrops
which cannot override Minecraft 1.20.1's static Block.getDrops().
Use real loot-table condition and keep typed BlockStateTag on the
returned BlockItem. Crafted NBT variants still use cp12MarkerType.
"""
from pathlib import Path
import sys,json
if len(sys.argv)!=2:raise SystemExit("Usage: v233_cp12_marker_survival_drop_compilation_fix.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
block=src/"common/block/crystal/EclipseCrystalMarkerBlock.java"
s=block.read_text(encoding="utf-8")
old='''    /** Never lose the exact marker mode when mined in Survival. */
    @Override public java.util.List<ItemStack> getDrops(BlockState state,
                        net.minecraft.world.level.storage.loot.LootParams.Builder builder){
        return java.util.List.of(
            com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseCrystalMarkerItem.variant(
                AMItems.CRYSTAL_MARKER.get(),state.getValue(TYPE)));
    }
'''
if s.count(old)!=1:raise RuntimeError("CP12 v226 static Block#getDrops mismatch changed")
block.write_text(s.replace(old,"",1),encoding="utf-8")
# Preserve block state exactly with vanilla copy_state (ItemStack.BlockStateTag).
p=root/"src/main/generated/data/arsmagicalegacy/loot_tables/blocks/crystal_marker.json"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CrystalMarker block loot duplicate")
p.write_text(json.dumps({
 "type":"minecraft:block",
 "pools":[{"rolls":1,"entries":[{
    "type":"minecraft:item","name":"arsmagicalegacy:crystal_marker",
    "functions":[{"function":"minecraft:copy_state",
                  "block":"arsmagicalegacy:crystal_marker",
                  "properties":["type"]}]
 }],"conditions":[{"condition":"minecraft:survives_explosion"}]}]
},indent=2)+"\n",encoding="utf-8")
item=src/"common/item/EclipseCrystalMarkerItem.java"
s=item.read_text(encoding="utf-8")
old='''        int type=held.hasTag()?held.getTag().getInt("cp12MarkerType"):0;
        return state.setValue(EclipseCrystalMarkerBlock.TYPE,Math.max(0,Math.min(8,type)))'''
new='''        int type=held.hasTag()?held.getTag().getInt("cp12MarkerType"):0;
        // Vanilla block loot encodes the mined state in BlockStateTag.
        // Recipe outputs instead encode metadata in cp12MarkerType.
        var stateTag=held.getTagElement("BlockStateTag");
        if(stateTag!=null&&stateTag.contains("type",net.minecraft.nbt.Tag.TAG_STRING)){
            try{type=Integer.parseInt(stateTag.getString("type"));}
            catch(NumberFormatException ignored){type=0;}
        }
        return state.setValue(EclipseCrystalMarkerBlock.TYPE,Math.max(0,Math.min(8,type)))'''
if s.count(old)!=1:raise RuntimeError("Crystal Marker item placement source drift")
item.write_text(s.replace(old,new,1),encoding="utf-8")
tests=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12CrystalMarkerGameTests.java"
s=tests.read_text(encoding="utf-8")
old='''            var items=AMBlocks.CRYSTAL_MARKER.get().getDrops(state,
                new net.minecraft.world.level.storage.loot.LootParams.Builder(h.getLevel()));
            if(items.size()!=1||items.get(0).getTag()==null
                ||items.get(0).getTag().getInt("cp12MarkerType")!=i){'''
new='''            var items=net.minecraft.world.level.block.Block.getDrops(state,
                new net.minecraft.world.level.storage.loot.LootParams.Builder(h.getLevel())
                  .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.ORIGIN,
                     net.minecraft.world.phys.Vec3.atCenterOf(h.absolutePos(P)))
                  .withParameter(net.minecraft.world.level.storage.loot.parameters.LootContextParams.TOOL,
                     net.minecraft.world.item.ItemStack.EMPTY));
            var stateTag=items.size()==1?items.get(0).getTagElement("BlockStateTag"):null;
            if(stateTag==null||!Integer.toString(i).equals(stateTag.getString("type"))){'''
# v226 may use the BlockState instance getDrops form after the Forge
# compatibility patch. Both legacy forms have identical assertions.
alternative='''            var items=state.getDrops(
                new net.minecraft.world.level.storage.loot.LootParams.Builder(h.getLevel()));
            if(items.size()!=1||items.get(0).getTag()==null
                ||items.get(0).getTag().getInt("cp12MarkerType")!=i){'''
if s.count(old)==1:
    s=s.replace(old,new,1)
elif s.count(alternative)==1:
    s=s.replace(alternative,new,1)
elif s.count(new)==1:
    print("CP12 v2.33 Crystal Marker GameTest already updated")
else:
    raise RuntimeError("CP12 v226 GameTest getDrops source anchor changed")
tests.write_text(s,encoding="utf-8")
props=root/"gradle.properties";v=props.read_text(encoding="utf-8")
if v.count("mod_version=1.5.0-restored.232")!=1:raise RuntimeError("v2.33 after v2.32")
props.write_text(v.replace("mod_version=1.5.0-restored.232","mod_version=1.5.0-restored.233"),encoding="utf-8")
print("CP12 v2.33: repaired STATIC Block.getDrops API, real loot table copy_state of all nine marker modes; source only")
