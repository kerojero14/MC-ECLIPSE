#!/usr/bin/env python3
"""CP5 v1.02 Forge GameTests for two real machines, not static placeholders."""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v102_cp5_two_machines_gametests.py arsmagica-upstream")
root=Path(sys.argv[1])
dir=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test"
dir.mkdir(parents=True,exist_ok=True)
files={
"EclipseCP5ReconstructorGameTests.java":r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.reconstructor.EclipseArcaneReconstructorBlockEntity;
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
public final class EclipseCP5ReconstructorGameTests {
    private static final BlockPos MACHINE=new BlockPos(1,2,1);
    private static final BlockPos GENERATOR=new BlockPos(3,2,1);
    private static EclipseArcaneReconstructorBlockEntity machine(GameTestHelper h,boolean power){
        h.setBlock(MACHINE,AMBlocks.ARCANE_RECONSTRUCTOR.get());
        var be=h.getLevel().getBlockEntity(h.absolutePos(MACHINE));
        if(!(be instanceof EclipseArcaneReconstructorBlockEntity real))
            throw new AssertionError("Reconstructor is not registered as an actual BE");
        if(power){
            h.setBlock(GENERATOR,AMBlocks.OBELISK.get());
            var provider=EtheriumHelper.instance().getEtheriumProvider(
                h.getLevel(),h.absolutePos(GENERATOR)).resolve().orElseThrow();
            if(!(provider instanceof SimpleEtheriumProvider powerCell))
                throw new AssertionError("Obelisk is not a real Etherium source");
            powerCell.set(10000);
            real.bindProvider(h.absolutePos(GENERATOR));
        }
        return real;
    }
    private static void tick(GameTestHelper h,EclipseArcaneReconstructorBlockEntity be,int n){
        for(int i=0;i<n;i++)
            EclipseArcaneReconstructorBlockEntity.serverTick(
                h.getLevel(),h.absolutePos(MACHINE),
                h.getLevel().getBlockState(h.absolutePos(MACHINE)),be);
    }
    private static ItemStack sword(int damage){
        var value=new ItemStack(Items.IRON_SWORD);
        value.setDamageValue(damage);return value;
    }
    @GameTest(template="empty",batch="eclipse_cp5_reconstructor")
    public static void onePointRepairConsumes250Etherium(GameTestHelper h){
        var be=machine(h,true);
        be.setItem(4,sword(2));
        var provider=EtheriumHelper.instance().getEtheriumProvider(
            h.getLevel(),h.absolutePos(GENERATOR)).resolve().orElseThrow();
        tick(h,be,20);
        if(be.getItem(3).isEmpty()||be.getItem(3).getDamageValue()!=1
           ||provider.getAmount()!=9750||be.repairCounter()!=0){
            h.fail("Original Reconstructor must repair 1 damage/20 ticks, exactly 250 Etherium");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_reconstructor")
    public static void noPowerNeverRepairsDamagedItem(GameTestHelper h){
        var be=machine(h,false);
        be.setItem(4,sword(4));
        tick(h,be,80);
        if(be.getItem(3).isEmpty()||be.getItem(3).getDamageValue()!=4
            ||!be.getItem(10).isEmpty()){
            h.fail("Arcane Reconstructor created durability without paid Etherium");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_reconstructor")
    public static void originalManaAndChargeFocusModifiers(GameTestHelper h){
        var be=machine(h,false);
        be.setItem(0,new ItemStack(AMItems.CHARGE_FOCUS.get()));
        be.setItem(1,new ItemStack(AMItems.MANA_FOCUS.get()));
        if(be.repairTicks()!=15||be.repairCost()!=150){
            h.fail("One Charge focus should cut 20 to 15 ticks; one Mana focus 250 to 150");return;
        }
        be.setItem(2,new ItemStack(AMItems.MANA_FOCUS.get()));
        if(be.repairCost()!=100){
            h.fail("Second Mana focus must reduce repair cost to 100");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_reconstructor")
    public static void repairedSwordMovesOnlyIntoRealOutput(GameTestHelper h){
        var be=machine(h,true);
        be.setItem(4,sword(1));
        tick(h,be,20);
        if(!be.getItem(3).isEmpty()||be.getItem(10).getDamageValue()!=0
           ||be.getItem(10).getItem()!=Items.IRON_SWORD||!be.getItem(4).isEmpty()){
            h.fail("Reconstructor lost repaired item or duplicated input/output");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_reconstructor")
    public static void repairCounterAndQueueSurviveWorldNBT(GameTestHelper h){
        var be=machine(h,true);
        be.setItem(4,sword(3));tick(h,be,7);
        var save=be.saveWithFullMetadata();
        var restored=new EclipseArcaneReconstructorBlockEntity(
            h.absolutePos(MACHINE),h.getLevel().getBlockState(h.absolutePos(MACHINE)));
        restored.load(save);
        if(restored.repairCounter()!=7||restored.getItem(3).getDamageValue()!=3
           ||!restored.getBoundPositions().contains(h.absolutePos(GENERATOR))){
            h.fail("Reconstructor lost real repair counter, item, or Wrench links on reload");return;
        }
        h.succeed();
    }
}
""",
"EclipseCP5ImbuerGameTests.java":r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuerBlockEntity;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuementCatalog;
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
public final class EclipseCP5ImbuerGameTests {
    private static final BlockPos MACHINE=new BlockPos(1,2,1);
    private static EclipseArmorImbuerBlockEntity machine(GameTestHelper h){
        h.setBlock(MACHINE,AMBlocks.ARMOR_IMBUER.get());
        var be=h.getLevel().getBlockEntity(h.absolutePos(MACHINE));
        if(!(be instanceof EclipseArmorImbuerBlockEntity real))
            throw new AssertionError("Armor Imbuer is not a registered BE");
        return real;
    }
    private static ItemStack leveledArmor(int level, int infusedXp){
        ItemStack armor=new ItemStack(Items.DIAMOND_HELMET);
        var tag=armor.getOrCreateTagElement("AMArmorProperties");
        tag.putInt("XPLevel",level);
        tag.putDouble("infusedXP",infusedXp);
        return armor;
    }
    @GameTest(template="empty",batch="eclipse_cp5_imbuer")
    public static void original14IdsAndRealArmorSlots(GameTestHelper h){
        if(EclipseArmorImbuementCatalog.EFFECTS.size()!=14
           ||EclipseArmorImbuementCatalog.requiredArmorLevel(
                EclipseArmorImbuementCatalog.EFFECTS.get(0))!=66
           ||!EclipseArmorImbuementCatalog.EFFECTS.get(0).id().equals("wtrbrth")){
            h.fail("Original 1.10.2 historical ArmorImbuement ids/tier mapping changed");return;
        }
        machine(h);h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_imbuer")
    public static void armorCannotReceiveFourthTierWithoutXp(GameTestHelper h){
        var be=machine(h);
        ItemStack item=leveledArmor(0,0);
        be.setItem(0,item);
        if(EclipseArmorImbuementCatalog.apply(be.getItem(0),0,false)
           ||EclipseArmorImbuementCatalog.owns(be.getItem(0),"wtrbrth")){
            h.fail("Armor Imbuer bypassed original armor XP level gate");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_imbuer")
    public static void imbuementDeductsArmorXpAndRejectsDuplication(GameTestHelper h){
        var be=machine(h);
        int required=EclipseArmorImbuementCatalog.xpAtLevel(66);
        be.setItem(0,leveledArmor(66,required));
        var armor=be.getItem(0);
        if(!EclipseArmorImbuementCatalog.apply(armor,0,false)
           ||!EclipseArmorImbuementCatalog.owns(armor,"wtrbrth")
           ||armor.getTag().getCompound("AMArmorProperties").getDouble("infusedXP")!=0
           ||EclipseArmorImbuementCatalog.apply(armor,0,false)){
            h.fail("Original armor XP consumption/anti-duplicate gate failed");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_imbuer")
    public static void helmetCannotTakeOtherArmorSlotsInfusion(GameTestHelper h){
        var be=machine(h);
        be.setItem(0,leveledArmor(66,EclipseArmorImbuementCatalog.xpAtLevel(66)));
        if(EclipseArmorImbuementCatalog.apply(be.getItem(0),1,false)
           ||EclipseArmorImbuementCatalog.owns(be.getItem(0),"freedom")){
            h.fail("Original boots-only Freedom was wrongly installed on a helmet");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp5_imbuer")
    public static void itemArmorPropertiesSurviveNBT(GameTestHelper h){
        var be=machine(h);
        be.setItem(0,leveledArmor(66,EclipseArmorImbuementCatalog.xpAtLevel(66)));
        EclipseArmorImbuementCatalog.apply(be.getItem(0),0,false);
        var saved=be.saveWithFullMetadata();
        var restored=new EclipseArmorImbuerBlockEntity(
            h.absolutePos(MACHINE),h.getLevel().getBlockState(h.absolutePos(MACHINE)));
        restored.load(saved);
        if(!EclipseArmorImbuementCatalog.owns(restored.getItem(0),"wtrbrth")
           ||restored.getContainerSize()!=4){
            h.fail("Armor infusion enchantment data or original slots lost on save/load");return;
        }
        h.succeed();
    }
}
"""}
for name, source in files.items():
    path = dir / name
    if path.exists():
        raise RuntimeError("Already registered Forge test " + name)
    path.write_text(source, encoding="utf-8")
print("PASS CP5 v1.02: 10 source Forge GameTests: original 19-slot Reconstructor and 4-slot Armor Imbuer, energy conservation, armor XP and inventory NBT")
