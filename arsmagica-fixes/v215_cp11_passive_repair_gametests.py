#!/usr/bin/env python3
"""CP11 v2.15 – make exact mana-armor set discount testable (3 GameTests).

The original 1.10.2 archmage tier in ItemsCommonProxy is COMMENTED OUT.
DO NOT invent four supposedly historical craftable Archmage items.
Only already registered Mage, Battlemage, and existing Guardian UNIQUE
equipment need working fractional passive repair.

Three regression tests are defined, NOT executed:
- full matching four-piece set gets 25% discount, mixed/partial does not
- original per-armor fractional repair bank survives ItemStack NBT
- tested local armorXP level 66, no false Archmage registration necessary.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v215_cp11_passive_repair_gametests.py upstream")
root=Path(sys.argv[1]);src=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy"
p=src/"common/block/imbuer/EclipseManaArmorRepairEvents.java"
s=p.read_text(encoding="utf-8")
old="""    public static double repairBank(ItemStack stack){
        CompoundTag root=stack.getTagElement("AMArmorProperties");
        return root==null?0:root.getDouble(BANK);
    }"""
new="""    public static double repairBank(ItemStack stack){
        CompoundTag root=stack.getTagElement("AMArmorProperties");
        return root==null?0:root.getDouble(BANK);
    }
    /** Server and GameTest share the ORIGINAL four-piece discount formula:
     * complete matching set -> cost * 0.75; incomplete or mixed -> no.
     */
    public static double fullSetAdjustedCost(double cost,int pieces,boolean same){
        return pieces==4&&same?cost*.75d:cost;
    }"""
if s.count(old)!=1:raise RuntimeError("CP11 v2.15 repair bank anchor changed")
s=s.replace(old,new,1)
old="""        boolean fullSet=equipped==4&&sameMaterial;
        if(fullSet)cost*=.75d;"""
new="""        cost=fullSetAdjustedCost(cost,equipped,sameMaterial);"""
if s.count(old)!=1:raise RuntimeError("CP11 v2.15 fullset formula anchor changed")
p.write_text(s.replace(old,new,1),encoding="utf-8")
p=root/"src/test/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP11ManaArmorRepairGameTests.java"
if p.exists():raise RuntimeError("CP11 v2.15 test already exists")
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseManaArmorRepairEvents;
import com.github.minecraftschurlimods.arsmagicalegacy.common.block.imbuer.EclipseArmorImbuementCatalog;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@PrefixGameTestTemplate(false)
@GameTestHolder("arsmagicalegacy")
public final class EclipseCP11ManaArmorRepairGameTests {
    @GameTest(template="empty",batch="eclipse_cp11_mana_armor")
    public static void matchingFullSetOnlyDiscountsTwentyFivePercent(GameTestHelper h){
        double cost=4*.31034125d;
        double full=EclipseManaArmorRepairEvents.fullSetAdjustedCost(cost,4,true);
        double mixed=EclipseManaArmorRepairEvents.fullSetAdjustedCost(cost,4,false);
        double partial=EclipseManaArmorRepairEvents.fullSetAdjustedCost(cost,3,true);
        if(Math.abs(full-cost*.75d)>.00000001d
           ||Math.abs(mixed-cost)>.00000001d
           ||Math.abs(partial-cost)>.00000001d){
            h.fail("Armor mana discount must require four pieces of same set");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp11_mana_armor")
    public static void fractionalRepairBankIsSavedOnActualEquipment(GameTestHelper h){
        ItemStack armor=new ItemStack(AMItems.MAGE_CHESTPLATE.get());
        armor.getOrCreateTagElement("AMArmorProperties")
             .putDouble("cp11ManaRepairBank",.744d);
        ItemStack copy=ItemStack.of(armor.save(new CompoundTag()));
        if(Math.abs(EclipseManaArmorRepairEvents.repairBank(copy)-.744d)>.000001d){
            h.fail("Fractional armor repair bank lost on save/reload");return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp11_mana_armor")
    public static void originalTierIvLevel66StillReachable(GameTestHelper h){
        int xp=EclipseArmorImbuementCatalog.xpAtLevel(66);
        if(xp!=11097||EclipseArmorImbuementCatalog.levelAtXP(xp)!=66){
            h.fail("Real armor XP accumulation cannot reach tier-IV level 66");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.214")!=1:raise RuntimeError("CP11 v2.15 needs v2.14")
props.write_text(s.replace("mod_version=1.5.0-restored.214","mod_version=1.5.0-restored.215"),encoding="utf-8")
print("CP11 v2.15 original full-set 25 percent mana discount+bank test hooks; 3 more GameTests DEFINED, total 67, unrun")
