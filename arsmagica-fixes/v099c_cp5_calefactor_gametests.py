#!/usr/bin/env python3
"""CP5 Calefactor Forge GameTests with real vanilla SMELTING registry and Etherium."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v099c_cp5_calefactor_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
file=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP5CalefactorGameTests.java"
if file.exists():raise RuntimeError("CP5 duplicate Calefactor GameTest class")
file.parent.mkdir(parents=True,exist_ok=True)
file.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.calefactor.EclipseCalefactorBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.EtheriumHelper;
import com.github.minecraftschurlimods.arsmagicalegacy.common.etherium.SimpleEtheriumProvider;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP5CalefactorGameTests {
    private static final BlockPos MACHINE=new BlockPos(1,2,1);
    private static final BlockPos GENERATOR=new BlockPos(3,2,1);

    private static EclipseCalefactorBlockEntity setup(GameTestHelper h,boolean fuel){
        h.setBlock(MACHINE,AMBlocks.CALEFACTOR.get());
        var be=h.getLevel().getBlockEntity(h.absolutePos(MACHINE));
        if(!(be instanceof EclipseCalefactorBlockEntity machine))
            throw new AssertionError("Calefactor is not a registered BlockEntity");
        machine.setItem(0,new ItemStack(Items.RAW_IRON));
        if(fuel){
            h.setBlock(GENERATOR,AMBlocks.OBELISK.get());
            var provider=EtheriumHelper.instance().getEtheriumProvider(
                h.getLevel(),h.absolutePos(GENERATOR)).resolve().orElseThrow();
            if(!(provider instanceof SimpleEtheriumProvider storage))
                throw new AssertionError("Obelisk has no real Etherium provider");
            storage.set(5000);
            machine.bindProvider(h.absolutePos(GENERATOR));
        }
        return machine;
    }

    @GameTest(template="empty",batch="eclipse_cp5_calefactor")
    public static void actualIronSmeltsAt220TicksAnd187Etherium(GameTestHelper h){
        var machine=setup(h,true);
        var level=h.getLevel();
        var pos=h.absolutePos(MACHINE);
        var source=EtheriumHelper.instance().getEtheriumProvider(
            level,h.absolutePos(GENERATOR)).resolve().orElseThrow();
        if(machine.getModifiedCookTime()!=220
           ||machine.powerPerTickMilli()!=850){
            h.fail("Original Calefactor baseline must be 220 ticks / 0.85 Etherium");return;
        }
        for(int i=0;i<220;i++)
            EclipseCalefactorBlockEntity.serverTick(level,pos,level.getBlockState(pos),machine);
        if(!machine.getItem(0).isEmpty() ||machine.getItem(1).getItem()!=Items.IRON_INGOT
           ||machine.getItem(1).getCount()!=1
           ||machine.progress()!=0||source.getAmount()!=5000-187){
            h.fail("Calefactor failed actual vanilla smelting or spent wrong 187 Etherium");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_calefactor")
    public static void machineCannotSmeltWithoutPower(GameTestHelper h){
        var machine=setup(h,false);
        for(int i=0;i<220;i++)
            EclipseCalefactorBlockEntity.serverTick(h.getLevel(),h.absolutePos(MACHINE),
                h.getLevel().getBlockState(h.absolutePos(MACHINE)),machine);
        if(!machine.getItem(1).isEmpty()||machine.getItem(0).getCount()!=1){
            h.fail("Calefactor generated smelting items without any Etherium");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_calefactor")
    public static void focusCostsMatchOriginalBytecode(GameTestHelper h){
        var machine=setup(h,false);
        machine.setItem(2,new ItemStack(AMItems.CHARGE_FOCUS.get()));
        if(machine.getModifiedCookTime()!=110||machine.powerPerTickMilli()!=1913){
            h.fail("Charge Focus must halve 220-tick time and multiply 850 milliEtherium by 2.25");return;
        }
        machine.setItem(3,new ItemStack(AMItems.MANA_FOCUS.get()));
        if(machine.getModifiedCookTime()!=110||machine.powerPerTickMilli()!=956){
            h.fail("Mana Focus must halve Charge Focus Etherium multiplier");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_calefactor")
    public static void fractionalProgressAndLinksSurviveSaveReload(GameTestHelper h){
        var machine=setup(h,true);
        var level=h.getLevel();var pos=h.absolutePos(MACHINE);
        EclipseCalefactorBlockEntity.serverTick(level,pos,level.getBlockState(pos),machine);
        var tag=machine.saveWithFullMetadata();
        var restored=new EclipseCalefactorBlockEntity(pos,level.getBlockState(pos));
        restored.load(tag);
        if(restored.progress()!=1||restored.remainderMilli()!=850
           ||restored.getItem(0).getItem()!=Items.RAW_IRON
           ||!restored.getBoundPositions().contains(h.absolutePos(GENERATOR))){
            h.fail("Original Calefactor lost paid progress, fractional charge or Wrench link");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_calefactor")
    public static void fullOutputCannotBurnOrConsumeInputs(GameTestHelper h){
        var machine=setup(h,true);
        machine.setItem(1,new ItemStack(Items.GOLD_INGOT,64));
        var before=EtheriumHelper.instance().getEtheriumProvider(
            h.getLevel(),h.absolutePos(GENERATOR)).resolve().orElseThrow().getAmount();
        for(int i=0;i<250;i++)
            EclipseCalefactorBlockEntity.serverTick(h.getLevel(),h.absolutePos(MACHINE),
                h.getLevel().getBlockState(h.absolutePos(MACHINE)),machine);
        if(machine.progress()!=0||machine.getItem(0).getCount()!=1
           ||machine.getItem(1).getCount()!=64){
            h.fail("Blocked Calefactor output consumed materials");return;
        }
        var after=EtheriumHelper.instance().getEtheriumProvider(
            h.getLevel(),h.absolutePos(GENERATOR)).resolve().orElseThrow().getAmount();
        if(after!=before){h.fail("Blocked output still consumed Etherium");return;}
        h.succeed();
    }
}
""",encoding="utf-8")
print("PASS CP5 v0.99c 5 Calefactor Forge tests: 220 ticks/187 Etherium, no-power, foci, save, blocked output")
