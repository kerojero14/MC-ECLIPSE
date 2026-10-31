#!/usr/bin/env python3
"""CP7 v1.42 – 9 real Forge GameTests for spell doors and portal-index safety.

Original SpellSealedDoor uses 3 ghost runes + 1 REAL spell stack,
ordered SpellComponents, sequence timeout 10 ticks, open 40 ticks.
CP7 cross-dimension is an extension, not a feature in 1.10.2 originals.
Tests are added to source but not run until GitHub Actions quota recovers.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v142_cp7_spell_portal_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
folder=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
folder.mkdir(parents=True,exist_ok=True)
door=folder/"EclipseCP7SpellSealedDoorGameTests.java"
if door.exists():raise RuntimeError("CP7 spell door tests already installed")
door.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.ArsMagicaAPI;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.ShapeGroup;
import com.github.minecraftschurlimods.arsmagicalegacy.api.spell.SpellStack;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseSpellSealedDoorBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMSpellParts;
import com.github.minecraftschurlimods.arsmagicalegacy.common.spell.Spell;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP7SpellSealedDoorGameTests {
    private static final BlockPos POS=new BlockPos(2,2,2);
    private static EclipseSpellSealedDoorBlockEntity place(GameTestHelper h){
        var block=AMBlocks.SPELL_SEALED_DOOR.get();
        h.setBlock(POS,block.defaultBlockState()
            .setValue(DoorBlock.HALF,DoubleBlockHalf.LOWER));
        h.setBlock(POS.above(),block.defaultBlockState()
            .setValue(DoorBlock.HALF,DoubleBlockHalf.UPPER));
        return (EclipseSpellSealedDoorBlockEntity)h.getBlockEntity(POS);
    }
    private static void configure(EclipseSpellSealedDoorBlockEntity be){
        var stack=new ItemStack(AMItems.SPELL.get());
        var spell=Spell.of(SpellStack.of(
            AMSpellParts.HEAL.get(),AMSpellParts.DIG.get()),
            ShapeGroup.of(AMSpellParts.TOUCH.get()));
        ArsMagicaAPI.get().getSpellHelper().setSpell(stack,spell);
        be.inventory().insertItem(3,stack,false);
        be.rebuildSpellKey();
    }
    @GameTest(template="empty",batch="eclipse_cp7_spell_door")
    public static void fourSlotOriginalAndOnlySpellInFourth(GameTestHelper h){
        var be=place(h);
        if(be.inventory().getSlots()!=4 ||
           be.inventory().getSlotLimit(3)!=1 ||
           be.inventory().isItemValid(3,new ItemStack(Items.DIAMOND)) ||
           !be.inventory().isItemValid(3,new ItemStack(AMItems.SPELL.get()))){
            h.fail("Historical Spell Door must have 3 ghost rune slots + 1 actual SpellItem slot");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_spell_door")
    public static void twoOrderedRealComponentsOpenDoor(GameTestHelper h){
        var be=place(h);configure(be);
        long now=h.getLevel().getGameTime();
        if(be.configuredLength()!=2
           ||be.acceptComponent(AMSpellParts.HEAL.get().getId(),now)
           ||!be.acceptComponent(AMSpellParts.DIG.get().getId(),now+1)
           ||!h.getBlockState(POS).getValue(DoorBlock.OPEN)){
            h.fail("Correct two-component Spell must open Spell-Sealed Door");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_spell_door")
    public static void wrongOrderNeverOpensDoor(GameTestHelper h){
        var be=place(h);configure(be);
        long now=h.getLevel().getGameTime();
        if(be.acceptComponent(AMSpellParts.DIG.get().getId(),now) ||
           be.acceptComponent(AMSpellParts.HEAL.get().getId(),now+1) ||
           h.getBlockState(POS).getValue(DoorBlock.OPEN)){
            h.fail("Wrong component order opened Spell-Sealed Door");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_spell_door")
    public static void elevenTickGapInvalidatesPartialSpell(GameTestHelper h){
        var be=place(h);configure(be);
        long now=h.getLevel().getGameTime();
        be.acceptComponent(AMSpellParts.HEAL.get().getId(),now);
        if(be.acceptComponent(AMSpellParts.DIG.get().getId(),now+11) ||
           h.getBlockState(POS).getValue(DoorBlock.OPEN)){
            h.fail("Spell part chain older than 10 ticks opened the door");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_spell_door")
    public static void spellDoorClosesAfterFortyServerTicks(GameTestHelper h){
        var be=place(h);configure(be);
        long now=h.getLevel().getGameTime();
        be.acceptComponent(AMSpellParts.HEAL.get().getId(),now);
        be.acceptComponent(AMSpellParts.DIG.get().getId(),now+1);
        h.runAfterDelay(45,()->{
            var live=(EclipseSpellSealedDoorBlockEntity)h.getBlockEntity(POS);
            EclipseSpellSealedDoorBlockEntity.serverTick(h.getLevel(),live.getBlockPos(),live);
            if(h.getBlockState(POS).getValue(DoorBlock.OPEN))
                h.fail("Spell Door remained open after the original 40-tick period");
            else h.succeed();
        });
    }
    @GameTest(template="empty",batch="eclipse_cp7_spell_door")
    public static void maliciousNbtSizeCannotChangeSlotCount(GameTestHelper h){
        var be=place(h);configure(be);
        CompoundTag tag=be.saveWithFullMetadata();
        tag.getCompound("cp7_sealed_inventory").putInt("Size",9000);
        var restored=new EclipseSpellSealedDoorBlockEntity(be.getBlockPos(),be.getBlockState());
        restored.load(tag);
        if(restored.inventory().getSlots()!=4 ||
           !restored.inventory().getStackInSlot(3).is(AMItems.SPELL.get()) ||
           restored.configuredLength()!=2){
            h.fail("Reload altered original slot count or lost the installed valid spell");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
portal=folder/"EclipseCP7CrossDimensionIndexGameTests.java"
if portal.exists():raise RuntimeError("CP7 portal index tests already installed")
portal.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.keystone.EclipseKeystoneGatewayIndex;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP7CrossDimensionIndexGameTests {
    private static final BlockPos POS=new BlockPos(2,2,2);

    @GameTest(template="empty",batch="eclipse_cp7_portal_index")
    public static void zeroRuneKeyNeverCrossesDimensions(GameTestHelper h){
        var index=new EclipseKeystoneGatewayIndex();
        index.register(h.getLevel(),h.absolutePos(POS),0);
        if(index.findOtherDimension(h.getLevel(),h.absolutePos(POS),0)!=null){
            h.fail("Unkeyed Keystone must never cross dimensions");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_portal_index")
    public static void sameDimensionGateNotSelectedAsCrossDimensionTarget(GameTestHelper h){
        var index=new EclipseKeystoneGatewayIndex();
        index.register(h.getLevel(),h.absolutePos(POS),0x100020003L);
        if(index.findOtherDimension(h.getLevel(),h.absolutePos(POS),0x100020003L)!=null){
            h.fail("Same-dimension gate selected by cross-dimension fallback");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp7_portal_index")
    public static void gatewayIndexNbtPersistsOnlyLegitimateCoordinates(GameTestHelper h){
        var index=new EclipseKeystoneGatewayIndex();
        var pos=h.absolutePos(POS);
        index.register(h.getLevel(),pos,0x100020003L);
        CompoundTag data=index.save(new CompoundTag());
        var restored=EclipseKeystoneGatewayIndex.load(data);
        CompoundTag again=restored.save(new CompoundTag());
        if(!data.equals(again) ||data.getList("gates",10).size()!=1){
            h.fail("Gateway index lost valid location across SavedData save/load");return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
p=root/"gradle.properties";s=p.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.141")!=1:raise RuntimeError("CP7 v1.42 requires v1.41")
p.write_text(s.replace("mod_version=1.5.0-restored.141",
                       "mod_version=1.5.0-restored.142"),encoding="utf-8")
print("CP7 v1.42: 9 Java Forge GameTests staged: real Spell door seq/timer/NBT and guarded portal index; no execution claimed")
