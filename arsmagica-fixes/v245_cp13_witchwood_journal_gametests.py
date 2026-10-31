#!/usr/bin/env python3
"""CP13 v2.45: nine discoverable Forge GameTests for the original
Witchwood small-tree fix, real grove registries, Journal 10 XP
transactions, owner binding, NBT and lack of free XP.
Definitions only. Running on a real Forge GameTestServer is still open.
"""
from pathlib import Path
import sys
if len(sys.argv)!=2:raise SystemExit("Usage: v245_cp13_witchwood_journal_gametests.py upstream")
root=Path(sys.argv[1])
p=root/"src/main/java/com/github/minecraftschurlimods/arsmagicalegacy/test/EclipseCP13WitchwoodJournalGameTests.java"
p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise RuntimeError("CP13 GameTest class duplicate")
p.write_text(r"""package com.github.minecraftschurlimods.arsmagicalegacy.test;

import com.github.minecraftschurlimods.arsmagicalegacy.common.item.EclipseOriginalJournalItem;
import com.github.minecraftschurlimods.arsmagicalegacy.common.init.AMItems;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("arsmagicalegacy")
@PrefixGameTestTemplate(false)
public final class EclipseCP13WitchwoodJournalGameTests {
    private static final ResourceLocation SMALL=
        new ResourceLocation("arsmagicalegacy","witchwood_small_tree");

    @GameTest(template="empty",batch="eclipse_cp13_witchwood")
    public static void smallWitchwoodTreeConfiguredFeatureLoads(GameTestHelper h){
        var registry=h.getLevel().registryAccess().registryOrThrow(Registries.CONFIGURED_FEATURE);
        if(registry.get(SMALL)==null){
            h.fail("Small Witchwood tree configured feature is not in live registry");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_witchwood")
    public static void mixedForestAndGrovePlacedFeaturesLoad(GameTestHelper h){
        var cf=h.getLevel().registryAccess().registryOrThrow(Registries.CONFIGURED_FEATURE);
        var placed=h.getLevel().registryAccess().registryOrThrow(Registries.PLACED_FEATURE);
        if(cf.get(new ResourceLocation("arsmagicalegacy","witchwood_mixed_trees"))==null
           ||placed.get(new ResourceLocation("arsmagicalegacy","witchwood_grove"))==null){
            h.fail("Missing actual CP13 mixed Witchwood grove feature");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_journal")
    public static void journalHasOriginalArcaneAndWritableBookRecipe(GameTestHelper h){
        var recipe=h.getLevel().getRecipeManager().byKey(
            new ResourceLocation("arsmagicalegacy","journal"));
        if(recipe.isEmpty()||!recipe.get().getResultItem(h.getLevel().registryAccess())
            .is(AMItems.JOURNAL.get())){
            h.fail("Original Arcane essence + Writable Book journal recipe missing");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_journal")
    public static void unboundJournalCannotCreateXP(GameTestHelper h){
        var player=h.makeMockPlayer();
        var journal=new ItemStack(AMItems.JOURNAL.get());
        int before=player.totalExperience;
        int moved=EclipseOriginalJournalItem.move(player,journal,false);
        if(moved!=0||EclipseOriginalJournalItem.stored(journal)!=0
           ||player.totalExperience!=before){
            h.fail("Journal produced XP from an empty book");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_journal")
    public static void originalShiftDepositsExactlyTenRealXP(GameTestHelper h){
        var player=h.makeMockPlayer();
        player.giveExperiencePoints(17);
        var journal=new ItemStack(AMItems.JOURNAL.get());
        int moved=EclipseOriginalJournalItem.move(player,journal,true);
        if(moved!=10||EclipseOriginalJournalItem.stored(journal)!=10
           ||player.totalExperience!=7
           ||!player.getUUID().equals(EclipseOriginalJournalItem.owner(journal))){
            h.fail("Original 10-XP deposit, XP debit or owner binding failed");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_journal")
    public static void normalClickWithdrawsWithoutDuplication(GameTestHelper h){
        var player=h.makeMockPlayer();
        var journal=new ItemStack(AMItems.JOURNAL.get());
        player.giveExperiencePoints(20);
        EclipseOriginalJournalItem.move(player,journal,true);
        player.giveExperiencePoints(-10);
        int before=player.totalExperience;
        int moved=EclipseOriginalJournalItem.move(player,journal,false);
        if(moved!=10||player.totalExperience!=before+10
           ||EclipseOriginalJournalItem.stored(journal)!=0){
            h.fail("Journal withdraw duplicated or lost experience");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_journal")
    public static void foreignOwnerCannotStealOrDepositXP(GameTestHelper h){
        var owner=h.makeMockPlayer();
        var other=h.makeMockPlayer();
        var journal=new ItemStack(AMItems.JOURNAL.get());
        owner.giveExperiencePoints(10);
        EclipseOriginalJournalItem.move(owner,journal,true);
        // Mock players may use a fixed UUID; simulate a foreign owner in NBT.
        journal.getOrCreateTag().putUUID("cp13OwnerUuid",
            java.util.UUID.randomUUID());
        other.giveExperiencePoints(20);
        int before=other.totalExperience;
        if(EclipseOriginalJournalItem.move(other,journal,true)!=0
           ||EclipseOriginalJournalItem.move(other,journal,false)!=0
           ||other.totalExperience!=before
           ||EclipseOriginalJournalItem.stored(journal)!=10){
            h.fail("Foreign owner withdrew or deposited into bound Journal");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_journal")
    public static void journalXPAndOwnerPersistAfterItemStackNBT(GameTestHelper h){
        var player=h.makeMockPlayer();
        player.giveExperiencePoints(13);
        ItemStack original=new ItemStack(AMItems.JOURNAL.get());
        EclipseOriginalJournalItem.move(player,original,true);
        ItemStack restored=ItemStack.of(original.save(new net.minecraft.nbt.CompoundTag()));
        if(EclipseOriginalJournalItem.stored(restored)!=10
           ||!player.getUUID().equals(EclipseOriginalJournalItem.owner(restored))){
            h.fail("Journal lost owner/XP during NBT roundtrip");
            return;
        }
        h.succeed();
    }
    @GameTest(template="empty",batch="eclipse_cp13_journal")
    public static void onlyExistingXPDepositedEvenIfLessThanTen(GameTestHelper h){
        var player=h.makeMockPlayer();
        player.giveExperiencePoints(4);
        var journal=new ItemStack(AMItems.JOURNAL.get());
        int moved=EclipseOriginalJournalItem.move(player,journal,true);
        if(moved!=4||EclipseOriginalJournalItem.stored(journal)!=4
           ||player.totalExperience!=0){
            h.fail("Journal minted XP or ignored partial player balance");
            return;
        }
        h.succeed();
    }
}
""",encoding="utf-8")
props=root/"gradle.properties";s=props.read_text(encoding="utf-8")
if s.count("mod_version=1.5.0-restored.244")!=1:
 raise RuntimeError("CP13 v2.45 must follow v2.44")
props.write_text(s.replace("mod_version=1.5.0-restored.244",
                           "mod_version=1.5.0-restored.245"),encoding="utf-8")
print("CP13 v2.45: nine Forge GameTests registered in main, NONE executed")
