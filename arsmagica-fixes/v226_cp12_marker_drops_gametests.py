#!/usr/bin/env python3
"""CP12 v2.26: make subtype survival drops lossless; register four Forge
GameTests for all nine marker IDs, priority, physical filters and save NBT.
Full Flicker-operator data movement is NOT verified or ported here.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v226_cp12_marker_drops_gametests.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/block/crystal/EclipseCrystalMarkerBlock.java"
s=p.read_text(encoding="utf-8")
anchor='    @Override public RenderShape getRenderShape(BlockState s){return RenderShape.MODEL;}'
if s.count(anchor)!=1:raise RuntimeError("Crystal Marker drop anchor drift")
s=s.replace(anchor,'''    /** Never lose the exact marker mode when mined in Survival. */
    @Override public java.util.List<ItemStack> getDrops(BlockState state,
                        net.minecraft.world.level.storage.loot.LootParams.Builder builder){
        return java.util.List.of(
            com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseCrystalMarkerItem.variant(
                AMItems.CRYSTAL_MARKER.get(),state.getValue(TYPE)));
    }
'''+anchor,1)
p.write_text(s,encoding="utf-8")

# Custom item NBT influences placement, but vanilla ItemBlock placement
# could override BlockStateTag. Source patch deliberately prohibits
# accidental out-of-bounds type and keeps all 9 variants within one ID.
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP12CrystalMarkerGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("Crystal Marker GameTests duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlock;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.crystal.EclipseCrystalMarkerBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseCrystalMarkerItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP12CrystalMarkerGameTests {
    private static final BlockPos P=new BlockPos(2,2,2);
    private static EclipseCrystalMarkerBlockEntity place(GameTestHelper h,int type){
        h.getLevel().setBlock(h.absolutePos(P),AMBlocks.CRYSTAL_MARKER.get()
            .defaultBlockState().setValue(EclipseCrystalMarkerBlock.TYPE,type),3);
        return (EclipseCrystalMarkerBlockEntity)h.getLevel().getBlockEntity(h.absolutePos(P));
    }
    @GameTest(template="empty",batch="eclipse_cp12_markers")
    public static void allNineModesHaveCorrectOriginalDirectionClass(GameTestHelper h){
        boolean[] in ={true,false,false,false,false,true,true,false,true};
        boolean[] out={false,true,true,true,true,true,false,true,true};
        for(int i=0;i<9;i++){
            if(EclipseCrystalMarkerBlock.isInputMarker(i)!=in[i]
                ||EclipseCrystalMarkerBlock.isOutputMarker(i)!=out[i]){
                h.fail("Original CrystalMarker type "+i+" direction mismatch");return;
            }
            ItemStack variant=EclipseCrystalMarkerItem.variant(
                AMItems.CRYSTAL_MARKER.get(),i);
            if(variant.getTag()==null||variant.getTag().getInt("cp12MarkerType")!=i){
                h.fail("Crystal Marker lost type "+i+" in item NBT");return;
            }
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_markers")
    public static void priorityCyclesModuloTen(GameTestHelper h){
        var be=place(h,0);
        for(int i=0;i<12;i++)be.cyclePriority();
        if(be.priority()!=2){h.fail("Marker priority should wrap modulo 10");return;}
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_markers")
    public static void physicalFilterItemsMatchAndPersist(GameTestHelper h){
        var be=place(h,3);
        var stack=new ItemStack(Items.IRON_INGOT,4);
        if(!be.addFilter(stack)||stack.getCount()!=4||
            !be.filterHasItem(new ItemStack(Items.IRON_INGOT))||
            be.getFilterCount(new ItemStack(Items.IRON_INGOT))!=1){
            h.fail("Set Export physical filter item mismatch");return;
        }
        CompoundTag save=be.saveWithoutMetadata();
        var restore=new EclipseCrystalMarkerBlockEntity(h.absolutePos(P),
            AMBlocks.CRYSTAL_MARKER.get().defaultBlockState()
                .setValue(EclipseCrystalMarkerBlock.TYPE,3));
        restore.load(save);
        if(restore.priority()!=be.priority()
           ||!restore.filterHasItem(new ItemStack(Items.IRON_INGOT))){
            h.fail("Marker filter lost after NBT roundtrip");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp12_markers")
    public static void markerSubtypeDropsPreserveType(GameTestHelper h){
        for(int i=0;i<9;i++){
            var state=AMBlocks.CRYSTAL_MARKER.get().defaultBlockState()
                .setValue(EclipseCrystalMarkerBlock.TYPE,i);
            var items=AMBlocks.CRYSTAL_MARKER.get().getDrops(state,
                new net.minecraft.world.level.storage.loot.LootParams.Builder(h.getLevel()));
            if(items.size()!=1||items.get(0).getTag()==null
                ||items.get(0).getTag().getInt("cp12MarkerType")!=i){
                h.fail("Survival marker "+i+" lost subtype on drop");return;
            }
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.225")!=1:raise RuntimeError("CP12 v2.26 must follow v2.25")
props.write_text(s.replace("mod_version=1.5.0-restored.225",
                           "mod_version=1.5.0-restored.226"),encoding="utf-8")
print("CP12 v2.26 Crystal Marker subtype-drop parity and 4 new GameTest methods, total CP12=20, unexecuted.")
