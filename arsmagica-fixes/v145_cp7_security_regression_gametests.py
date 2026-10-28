#!/usr/bin/env python3
"""CP7 v1.45 – three Forge regression GameTests for remaining security gates.

Tests compile into Forge GameTest source but are NOT considered executed.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v145_cp7_security_regression_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
out=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP7PortalSpellSecurityGameTests.java"
out.parent.mkdir(parents=True,exist_ok=True)
if out.exists():raise RuntimeError("CP7 duplicate final security GameTests")
out.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneGatewayIndex;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneBreakProtection;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseKeystoneItem;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.DyeColor;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP7PortalSpellSecurityGameTests {
    private static final BlockPos POS=new BlockPos(2,2,2);
    private static EclipseSpellSealedDoorBlockEntity place(GameTestHelper h){
        var block=AMBlocks.SPELL_SEALED_DOOR.get();
        h.setBlock(POS,block.defaultBlockState()
                .setValue(DoorBlock.HALF,DoubleBlockHalf.LOWER));
        h.setBlock(POS.above(),block.defaultBlockState()
                .setValue(DoorBlock.HALF,DoubleBlockHalf.UPPER));
        return (EclipseSpellSealedDoorBlockEntity)h.getBlockEntity(POS);
    }
    @GameTest(template="empty",batch="eclipse_cp7_final_security")
    public static void sealedDoorCannotBeOpenedWithRedstone(GameTestHelper h){
        var be=place(h);
        h.setBlock(POS.north(),Blocks.REDSTONE_BLOCK);
        AMBlocks.SPELL_SEALED_DOOR.get().neighborChanged(h.getBlockState(POS),
                h.getLevel(),be.getBlockPos(),Blocks.REDSTONE_BLOCK,
                h.absolutePos(POS.north()),false);
        if(h.getBlockState(POS).getValue(DoorBlock.OPEN)){
            h.fail("Redstone bypassed the original Spell-Sealed component sequence");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_final_security")
    public static void invalidKeystoneCannotBreakSpellSealedDoor(GameTestHelper h){
        var be=place(h);
        be.inventory().setStackInSlot(0,
            new ItemStack(AMItems.COLORED_RUNE.get(DyeColor.RED)));
        be.inventory().setStackInSlot(1,
            new ItemStack(AMItems.COLORED_RUNE.get(DyeColor.BLUE)));
        be.inventory().setStackInSlot(2,
            new ItemStack(AMItems.COLORED_RUNE.get(DyeColor.GREEN)));
        var player=h.makeMockPlayer();
        var event=new BlockEvent.BreakEvent(h.getLevel(),be.getBlockPos(),
                 be.getBlockState(),player);
        EclipseKeystoneBreakProtection.onBreak(event);
        if(!event.isCanceled()){
            h.fail("No-Key player was allowed to break an authorized sealed door");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_final_security")
    public static void removingIndexedGatewayLeavesNoStaleDestination(GameTestHelper h){
        var index=new EclipseKeystoneGatewayIndex();
        BlockPos place=h.absolutePos(POS);
        long code=0x100020003L;
        index.register(h.getLevel(),place,code);
        index.remove(h.getLevel(),place);
        CompoundTag tag=index.save(new CompoundTag());
        if(tag.getList("gates",10).size()!=0){
            h.fail("Removed Keystone gateway persisted a stale linked target");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";p=props.read_text(encoding="utf-8")
if p.count("mod_version=1.5.0-restored.144")!=1:
    raise RuntimeError("CP7 v1.45 must follow v1.44")
props.write_text(p.replace("mod_version=1.5.0-restored.144",
                           "mod_version=1.5.0-restored.145"),encoding="utf-8")
print("CP7 v1.45 three Forge GameTests staged, 24 CP7 methods total; NONE executed")
