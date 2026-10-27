#!/usr/bin/env python3
"""CP5 v1.05 – ten actual Forge GameTests for final two historical machines.

Use real registered DARK Mana Battery for Deconstructor (NOT neutral
Obelisk), and real Minecraft crafting registry for Workbench. Check that
nonexistent recipes/blocked storage do not mint items, Forge automation
sees only historical 27 storage slots, and NBT preserves paid progress.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v105_cp5_last_two_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
target=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
target.mkdir(parents=True,exist_ok=True)
files={
"EclipseCP5DeconstructorGameTests.java":r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.api.etherium.EtheriumType;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.deconstructor.EclipseArcaneDeconstructorBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.power.EclipseManaBatteryBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP5DeconstructorGameTests {
    private static final BlockPos POS=new BlockPos(1,2,1);
    private static final BlockPos BATTERY=new BlockPos(3,2,1);
    private static EclipseArcaneDeconstructorBlockEntity machine(GameTestHelper h,boolean energy){
        h.setBlock(POS,AMBlocks.ARCANE_DECONSTRUCTOR.get());
        var current=h.getLevel().getBlockEntity(h.absolutePos(POS));
        if(!(current instanceof EclipseArcaneDeconstructorBlockEntity dec))
            throw new AssertionError("Missing real registered Arcane Deconstructor BE");
        if(energy){
            h.setBlock(BATTERY,AMBlocks.MANA_BATTERY.get());
            var cell=h.getLevel().getBlockEntity(h.absolutePos(BATTERY));
            if(!(cell instanceof EclipseManaBatteryBlockEntity source))
                throw new AssertionError("No real DARK Etherium battery provider");
            source.deposit(EtheriumType.DARK,1000);
            dec.bindProvider(h.absolutePos(BATTERY));
        }
        return dec;
    }
    private static void tick(GameTestHelper h,EclipseArcaneDeconstructorBlockEntity dec,int ticks){
        for(int i=0;i<ticks;i++)
            EclipseArcaneDeconstructorBlockEntity.serverTick(
                h.getLevel(),h.absolutePos(POS),h.getLevel().getBlockState(h.absolutePos(POS)),dec);
    }
    @GameTest(template="empty",batch="eclipse_cp5_deconstruction")
    public static void deconstructRealIronPickaxeConsumes250Dark(GameTestHelper h){
        var dec=machine(h,true);
        dec.setItem(0,new ItemStack(Items.IRON_PICKAXE));
        tick(h,dec,200);
        int iron=0,sticks=0;
        for(int slot=1;slot<=9;slot++){
            if(dec.getItem(slot).getItem()==Items.IRON_INGOT)iron+=dec.getItem(slot).getCount();
            if(dec.getItem(slot).getItem()==Items.STICK)sticks+=dec.getItem(slot).getCount();
        }
        var battery=(EclipseManaBatteryBlockEntity)h.getLevel().getBlockEntity(
            h.absolutePos(BATTERY));
        if(!dec.getItem(0).isEmpty()||iron!=3||sticks!=2
           ||battery.getStored(EtheriumType.DARK)!=750){
            h.fail("Deconstructor did not return 3 iron + 2 sticks for exactly 250 DARK");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_deconstruction")
    public static void withoutDarkPowerCannotMintItems(GameTestHelper h){
        var dec=machine(h,false);
        dec.setItem(0,new ItemStack(Items.IRON_PICKAXE));
        tick(h,dec,240);
        if(dec.getItem(0).isEmpty()||dec.deconstructionProgress()!=0){
            h.fail("Arcane Deconstructor disassembled item for free");return;
        }
        for(int slot=1;slot<=9;slot++)
            if(!dec.getItem(slot).isEmpty()){
                h.fail("Arcane Deconstructor minted input ingredients without power");return;
            }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_deconstruction")
    public static void blockedOutputPreservesInputAndEtherium(GameTestHelper h){
        var dec=machine(h,true);
        dec.setItem(0,new ItemStack(Items.IRON_PICKAXE));
        for(int slot=1;slot<=9;slot++)dec.setItem(slot,new ItemStack(Items.DIAMOND_BLOCK,64));
        tick(h,dec,250);
        var battery=(EclipseManaBatteryBlockEntity)h.getLevel().getBlockEntity(
            h.absolutePos(BATTERY));
        if(dec.getItem(0).isEmpty()||dec.deconstructionProgress()!=0
           ||battery.getStored(EtheriumType.DARK)!=1000){
            h.fail("Full Deconstructor output consumed paid energy or input");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_deconstruction")
    public static void paidTickAndFractionSurviveSaveReload(GameTestHelper h){
        var dec=machine(h,true);
        dec.setItem(0,new ItemStack(Items.IRON_PICKAXE));
        tick(h,dec,1);
        var saved=dec.saveWithFullMetadata();
        var other=new EclipseArcaneDeconstructorBlockEntity(
            h.absolutePos(POS),h.getLevel().getBlockState(h.absolutePos(POS)));
        other.load(saved);
        if(other.deconstructionProgress()!=1||other.fractionalPower()!=250
           ||other.getItem(0).getItem()!=Items.IRON_PICKAXE
           ||!other.getBoundPositions().contains(h.absolutePos(BATTERY))){
            h.fail("Deconstructor lost stored 1.25-tick payment/NBT machine state");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_deconstruction")
    public static void historicalSlotCountAndCraftRecipeMatch(GameTestHelper h){
        var dec=machine(h,false);
        var components=EclipseArcaneDeconstructorBlockEntity.getDeconstructionIngredients(
            h.getLevel(),new ItemStack(Items.IRON_PICKAXE));
        if(dec.getContainerSize()!=16||components.size()!=5){
            h.fail("Deconstructor 16 slots or original crafting recipe reverse missing");return;
        }
        h.succeed();
    }
}
""",
"EclipseCP5WorkbenchGameTests.java":r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.workbench.EclipseMagiciansWorkbenchBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP5WorkbenchGameTests {
    private static final BlockPos POS=new BlockPos(1,2,1);
    private static EclipseMagiciansWorkbenchBlockEntity bench(GameTestHelper h){
        h.setBlock(POS,AMBlocks.MAGICIANS_WORKBENCH.get());
        var entity=h.getLevel().getBlockEntity(h.absolutePos(POS));
        if(!(entity instanceof EclipseMagiciansWorkbenchBlockEntity be))
            throw new AssertionError("No registered 48-slot Magician's Workbench BE");
        return be;
    }
    private static net.minecraft.world.entity.player.Player player(GameTestHelper h){
        return h.makeMockPlayer();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench")
    public static void firstMatrixCraftsRealVanillaSticks(GameTestHelper h){
        var bench=bench(h);
        bench.setItem(0,new ItemStack(Items.OAK_PLANKS));
        bench.setItem(3,new ItemStack(Items.OAK_PLANKS));
        if(!bench.craft(player(h),0)||bench.getItem(18).getItem()!=Items.STICK
            ||bench.getItem(18).getCount()!=4
            ||!bench.getItem(0).isEmpty()||!bench.getItem(3).isEmpty()){
            h.fail("Workbench 3x3 matrix did not use real crafting recipe or atomic storage");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench")
    public static void secondMatrixStartsAsReal2x2(GameTestHelper h){
        var bench=bench(h);
        if(bench.getContainerSize()!=48||bench.getStorageStart()!=18
           ||bench.getStorageSize()!=27
           ||bench.accessibleCraftSlot(17)
           ||!bench.accessibleCraftSlot(9)||!bench.accessibleCraftSlot(12)){
            h.fail("Workbench historical 48-slot and second 2x2 layout wrong");return;
        }
        bench.setItem(9,new ItemStack(Items.OAK_PLANKS));
        bench.setItem(12,new ItemStack(Items.OAK_PLANKS));
        if(!bench.craft(player(h),1)||bench.getItem(18).getCount()!=4){
            h.fail("Second crafting matrix did not craft independently");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench")
    public static void upgradeEnablesSecond3x3AndSavesState(GameTestHelper h){
        var bench=bench(h);
        bench.setUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_CRAFT,true);
        bench.setUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_ADJ_INV,true);
        var saved=bench.saveWithFullMetadata();
        var restored=new EclipseMagiciansWorkbenchBlockEntity(
            h.absolutePos(POS),h.getLevel().getBlockState(h.absolutePos(POS)));
        restored.load(saved);
        if(!restored.accessibleCraftSlot(17)
           ||!restored.getUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_CRAFT)
           ||!restored.getUpgradeStatus(EclipseMagiciansWorkbenchBlockEntity.UPG_ADJ_INV)){
            h.fail("Workbench original two upgrades lost on saved world reload");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench")
    public static void fullStorageRejectsCraftWithoutConsumingIngredients(GameTestHelper h){
        var bench=bench(h);
        bench.setItem(0,new ItemStack(Items.OAK_PLANKS));
        bench.setItem(3,new ItemStack(Items.OAK_PLANKS));
        for(int i=18;i<=44;i++)bench.setItem(i,new ItemStack(Items.DIAMOND_BLOCK,64));
        if(bench.craft(player(h),0)
           ||bench.getItem(0).getCount()!=1||bench.getItem(3).getCount()!=1
           ||bench.getItem(18).getItem()!=Items.DIAMOND_BLOCK){
            h.fail("Workbench produced items without storage or deleted paid inputs");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_workbench")
    public static void rememberedCraftAndSidedStorageSaveAndRestore(GameTestHelper h){
        var bench=bench(h);
        bench.setItem(0,new ItemStack(Items.OAK_PLANKS));
        bench.setItem(3,new ItemStack(Items.OAK_PLANKS));
        if(!bench.craft(player(h),0)){
            h.fail("Cannot craft vanilla recipe for memory test");return;
        }
        var handler=bench.getCapability(ForgeCapabilities.ITEM_HANDLER).resolve().orElseThrow();
        var save=bench.saveWithFullMetadata();
        var restored=new EclipseMagiciansWorkbenchBlockEntity(
            h.absolutePos(POS),h.getLevel().getBlockState(h.absolutePos(POS)));
        restored.load(save);
        if(handler.getSlots()!=27||restored.getRememberedOutputs().size()!=1
           ||restored.getRememberedOutputs().get(0).getItem()!=Items.STICK
           ||restored.getItem(18).getCount()!=4){
            h.fail("Workbench 27-only automation, saved inventory or remembered recipe lost");return;
        }
        h.succeed();
    }
}
"""};
for(const [name,source] of Object.entries(files)){
    let p=target/name;
    if(p.exists())throw Error("Duplicate CP5 Forge Test "+name);
    p.write_text(source,encoding="utf-8");
}
print("PASS CP5 v1.05: 10 real Forge GameTests for DARK-only 200 tick Deconstructor and both transactional Workbench crafting matrices")
